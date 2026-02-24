"""
Celery tasks for the scraping task API service.
"""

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
                    run_name=f"embedding_run_{datetime.utcnow().isoformat()}",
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
                            text_parts = []
                            if desc.name:
                                text_parts.append(f"Product: {desc.name}")
                            if desc.description:
                                text_parts.append(f"Description: {desc.description}")
                            if desc.highlights:
                                highlights_text = " ".join(
                                    [f"{k}: {v}" for k, v in desc.highlights.items()]
                                )
                                text_parts.append(f"Highlights: {highlights_text}")

                            full_text = " ".join(text_parts)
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
