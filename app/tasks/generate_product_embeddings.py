"""
Celery tasks for the scraping task API service.
"""

import json
import logging
from datetime import datetime
from sqlalchemy import select, update
from celery import shared_task
from app.database.database import session_factory
from app.models.product_descriptions import ProductDescriptions
from app.models.product_embeddings import ProductEmbeddings
from app.models.embedding_model import EmbeddingModels
from app.models.embedding_runs_metadata import EmbeddingRunsMetadata
from sentence_transformers import SentenceTransformer
from app.core.constants import EmbeddingConstants
import pandas as pd

logger = logging.getLogger(__name__)

# Global model cache — keyed by model name, loaded once per worker process
_embedding_models = {}


def get_embedding_model(model_name: str) -> SentenceTransformer:
    """Get or create the embedding model instance."""
    if model_name not in _embedding_models:
        logger.info(f"Loading sentence transformer model: {model_name}")
        _embedding_models[model_name] = SentenceTransformer(model_name)
        logger.info(f"Model {model_name} loaded successfully")
    return _embedding_models[model_name]


def _parse_highlights(raw) -> dict:
    """Safely parse the highlights JSON column into a dict."""
    if pd.isna(raw) or raw == "":
        return {}
    try:
        return json.loads(str(raw))
    except (json.JSONDecodeError, TypeError):
        return {}


def build_rich_text(row: pd.Series) -> str:
    """
    Converts one product row into a clean, semantically rich text for embedding.
    """
    hl = _parse_highlights(row.get("highlights"))
    parts = []

    # 1. Product name
    name = str(row.get("name", "")).strip()
    if name:
        parts.append(f"Product: {name}")

    # 2. Brand + product type (pull from highlights before iterating specs)
    brand = hl.get("Brand", "")
    if brand and str(brand).strip().upper() not in EmbeddingConstants.SKIP_VALUES:
        parts.append(f"Brand: {brand}")

    ptype = hl.get("Type", "")
    if ptype and str(ptype).strip().upper() not in EmbeddingConstants.SKIP_VALUES:
        parts.append(f"Category: {ptype}")

    # 3. Price (natural language)
    price = row.get("price")
    if pd.notna(price) and price:
        parts.append(f"Price: {int(price)} rupees")

    # 4. Discount with human label so the model grasps value
    disc = row.get("discount_percent")
    if pd.notna(disc) and disc:
        disc = int(disc)
        if disc >= 70:
            label = "very high discount"
        elif disc >= 50:
            label = "heavy discount"
        elif disc >= 30:
            label = "good discount"
        else:
            label = "discount"
        original = (
            round(price / (1 - disc / 100)) if pd.notna(price) and disc < 100 else None
        )
        disc_str = f"Discount: {disc}% off ({label})"
        if original:
            disc_str += f", original price {int(original)} rupees"
        parts.append(disc_str)

    # 5. Social proof
    rating = row.get("rating")
    rating_count = row.get("rating_count")
    review_count = row.get("review_count")
    if pd.notna(rating) and rating:
        social = f"Rating: {rating} out of 5"
        if pd.notna(rating_count) and rating_count:
            social += f" by {int(rating_count)} customers"
        if pd.notna(review_count) and review_count:
            social += f" with {int(review_count)} reviews"
        parts.append(social)

    # 6. Spec fields (skip Brand/Type already added above)
    spec_parts = []
    for field in EmbeddingConstants.HIGHLIGHT_FIELDS:
        if field in ("Brand", "Type"):
            continue
        val = hl.get(field, "")
        if val and str(val).strip().upper() not in EmbeddingConstants.SKIP_VALUES:
            spec_parts.append(f"{field}: {val}")

    # 7. In-the-box contents
    in_box = hl.get("In the Box Contents", "")
    if in_box and str(in_box).strip().upper() not in EmbeddingConstants.SKIP_VALUES:
        spec_parts.append(f"In box: {in_box}")

    if spec_parts:
        parts.append("Specifications: " + " | ".join(spec_parts))

    return "\n".join(parts)


@shared_task(name="app.tasks.generate_product_embeddings")
def generate_product_embeddings():
    """
    Generate embeddings for all preferred product descriptions with embedding_status='pending'.
    Runs periodically; marks each description 'completed' or 'failed' after processing.
    """
    logger.info("Starting batch embedding generation")

    async def _generate_embeddings():
        async with session_factory() as db:
            try:
                # Query the single embedding model from the database
                result = await db.execute(
                    select(EmbeddingModels).where(EmbeddingModels.deleted_at.is_(None))
                )
                embedding_model_record = result.scalar_one_or_none()

                if not embedding_model_record:
                    logger.error(
                        "No embedding model found in the database. "
                        "Please seed the embedding_models table first."
                    )
                    return

                logger.info(
                    f"Processing with model: {embedding_model_record.embedding_model_name} "
                    f"(id={embedding_model_record.id})"
                )

                # Record a single embedding run
                run = EmbeddingRunsMetadata(
                    started_at=datetime.utcnow(),
                    total_attempted=0,
                    total_succeeded=0,
                    total_failed=0,
                )
                db.add(run)
                await db.commit()

                # Fetch a single batch of pending preferred descriptions and process them
                result = await db.execute(
                    select(ProductDescriptions)
                    .where(
                        ProductDescriptions.is_preferred == True,
                        ProductDescriptions.embedding_status == "pending",
                        ProductDescriptions.deleted_at.is_(None),
                    )
                    .limit(EmbeddingConstants.BATCH_SIZE)
                )
                descriptions_batch = result.scalars().all()

                logger.info(
                    f"Embedding run found {len(descriptions_batch)} pending descriptions"
                )

                batch_attempted = len(descriptions_batch)
                batch_succeeded = 0
                batch_failed = 0
                started = datetime.utcnow()

                if descriptions_batch:
                    model = get_embedding_model(
                        embedding_model_record.embedding_model_name
                    )

                    for desc in descriptions_batch:
                        try:
                            # Build text for embedding
                            row_dict = {
                                "name": desc.name,
                                "price": desc.price,
                                "discount_percent": desc.discount_percent,
                                "rating": desc.rating,
                                "rating_count": desc.rating_count,
                                "review_count": desc.review_count,
                                "highlights": desc.highlights,
                            }
                            full_text = build_rich_text(pd.Series(row_dict))
                            if not full_text.strip():
                                batch_failed += 1
                                await db.execute(
                                    update(ProductDescriptions)
                                    .where(ProductDescriptions.id == desc.id)
                                    .values(embedding_status="failed")
                                )
                                continue

                            # Generate embedding
                            embedding_vector = model.encode(
                                [full_text], convert_to_numpy=True
                            )[0]

                            # Upsert embedding row
                            existing = await db.execute(
                                select(ProductEmbeddings).where(
                                    ProductEmbeddings.product_description_id == desc.id,
                                    ProductEmbeddings.embedding_model_id
                                    == embedding_model_record.id,
                                )
                            )
                            existing_embedding = existing.scalar_one_or_none()

                            if existing_embedding:
                                existing_embedding.embedding_vector = (
                                    embedding_vector.tolist()
                                )
                                existing_embedding.updated_at = datetime.utcnow()
                            else:
                                db.add(
                                    ProductEmbeddings(
                                        product_description_id=desc.id,
                                        embedding_model_id=embedding_model_record.id,
                                        embedding_vector=embedding_vector.tolist(),
                                    )
                                )

                            # Mark description as embedded
                            await db.execute(
                                update(ProductDescriptions)
                                .where(ProductDescriptions.id == desc.id)
                                .values(
                                    embedding_status="completed",
                                    last_embedded_at=datetime.utcnow(),
                                )
                            )

                            batch_succeeded += 1

                        except Exception as e:
                            logger.exception(
                                f"Error embedding description {getattr(desc, 'id', '?')}: {e}"
                            )
                            batch_failed += 1
                            await db.execute(
                                update(ProductDescriptions)
                                .where(ProductDescriptions.id == desc.id)
                                .values(embedding_status="failed")
                            )

                    await db.commit()

                completed = datetime.utcnow()
                elapsed = (
                    (completed - started).total_seconds() if descriptions_batch else 0
                )

                # Update run metadata with results
                try:
                    run.total_attempted = batch_attempted
                    run.total_succeeded = batch_succeeded
                    run.total_failed = batch_failed
                    run.completed_at = completed
                    run.execution_time_seconds = elapsed
                    run.items_per_minute = (
                        (batch_succeeded / elapsed * 60) if elapsed > 0 else None
                    )
                    await db.commit()
                except Exception:
                    await db.rollback()

                logger.info(
                    f"Embedding run complete: attempted={batch_attempted} succeeded={batch_succeeded} failed={batch_failed} elapsed_s={elapsed}"
                )

            except Exception as e:
                logger.error(f"Error in embedding generation task: {str(e)}")
                await db.rollback()
                raise

    import asyncio

    asyncio.run(_generate_embeddings())
