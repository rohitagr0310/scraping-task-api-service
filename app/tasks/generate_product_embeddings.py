"""
Celery tasks for the scraping task API service.
"""

import asyncio
import logging
from datetime import datetime
import numpy as np

from celery import shared_task
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Configs
from app.core.constants import EmbeddingConstants
from app.models.embedding_model import EmbeddingModels
from app.models.embedding_runs_metadata import EmbeddingRunsMetadata
from app.models.product_descriptions import ProductDescriptions
from app.models.product_embeddings import ProductEmbeddings
from app.utils.embedding_utils import EmbeddingUtils

logger = logging.getLogger(__name__)

configs = Configs()


@shared_task(name="app.tasks.generate_product_embeddings")
def generate_product_embeddings():
    """
    Generate embeddings for all preferred product descriptions with embedding_status='pending'.
    Runs periodically; marks each description 'completed' or 'failed' after processing.
    Creates a fresh async engine per task invocation to avoid event loop issues with Celery.
    """

    async def _inner():
        logger.info("Starting batch embedding generation")

        # Create a fresh engine per task to avoid event loop conflicts.
        engine = create_async_engine(
            configs.DATABASE_URI,
            future=True,
        )
        SessionLocal = async_sessionmaker(
            bind=engine, class_=AsyncSession, expire_on_commit=False
        )

        try:
            async with SessionLocal() as db:
                # Query the single embedding model from the database
                result = await db.execute(
                    select(EmbeddingModels)
                    .where(EmbeddingModels.deleted_at.is_(None))
                    .order_by(EmbeddingModels.id.desc())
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

                # Step 1: Fetch a batch of pending descriptions
                result = await db.execute(
                    select(ProductDescriptions.id)
                    .where(
                        ProductDescriptions.is_preferred == True,
                        ProductDescriptions.embedding_status
                        == EmbeddingConstants.EMBEDDING_STATUS_PENDING,
                        ProductDescriptions.deleted_at.is_(None),
                    )
                    .limit(EmbeddingConstants.BATCH_SIZE)
                )
                pending_ids = list(result.scalars())

                if not pending_ids:
                    logger.info("No pending descriptions found")
                    return

                # Step 2: Mark them as "processing" to lock them
                await db.execute(
                    update(ProductDescriptions)
                    .where(ProductDescriptions.id.in_(pending_ids))
                    .values(
                        embedding_status=EmbeddingConstants.EMBEDDING_STATUS_PROCESSING
                    )
                )
                await db.commit()

                # Step 3: Fetch the full records for processing
                result = await db.execute(
                    select(ProductDescriptions).where(
                        ProductDescriptions.id.in_(pending_ids)
                    )
                )
                descriptions_batch = result.scalars().all()

                logger.info(
                    f"Embedding run found {len(descriptions_batch)} pending descriptions"
                )

                batch_attempted = len(descriptions_batch)
                batch_succeeded = 0
                batch_failed = 0
                started = datetime.utcnow()

                # Load the embedding model once for the entire batch
                model = EmbeddingUtils.get_embedding_model(
                    embedding_model_record.embedding_model_name
                )

                for desc in descriptions_batch:
                    try:
                        import pandas as pd

                        row_dict = {
                            "name": desc.name,
                            "price": float(desc.price)
                            if desc.price is not None
                            else None,
                            "discount_percent": float(desc.discount_percent)
                            if desc.discount_percent is not None
                            else None,
                            "rating": desc.rating,
                            "rating_count": desc.rating_count,
                            "review_count": desc.review_count,
                            "highlights": desc.highlights,
                        }
                        full_text = EmbeddingUtils.build_rich_text(pd.Series(row_dict))

                        if not full_text.strip():
                            logger.warning(
                                f"No rich text for description {desc.id}, skipping"
                            )
                            batch_failed += 1
                            await db.execute(
                                update(ProductDescriptions)
                                .where(ProductDescriptions.id == desc.id)
                                .values(
                                    embedding_status=EmbeddingConstants.EMBEDDING_STATUS_FAILED
                                )
                            )
                            continue

                        # Generate embedding
                        # Special-case multi-qa-mpnet-base-cos-v1: encode without model-side
                        # normalization then L2-normalize client-side for consistency.
                        if (
                            embedding_model_record.embedding_model_name
                            == EmbeddingConstants.MODEL_NAME
                        ):
                            embedding_vector = model.encode(
                                [full_text],
                                convert_to_numpy=True,
                                normalize_embeddings=False,
                            )[0]
                            norm = np.linalg.norm(embedding_vector)
                            if norm > 0:
                                embedding_vector = embedding_vector / norm
                        else:
                            embedding_vector = model.encode(
                                [full_text], convert_to_numpy=True
                            )[0]

                        # Upsert embedding row
                        existing_result = await db.execute(
                            select(ProductEmbeddings).where(
                                ProductEmbeddings.product_description_id == desc.id,
                                ProductEmbeddings.embedding_model_id
                                == embedding_model_record.id,
                            )
                        )
                        existing_embedding = existing_result.scalar_one_or_none()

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

                        # Mark description as completed
                        await db.execute(
                            update(ProductDescriptions)
                            .where(ProductDescriptions.id == desc.id)
                            .values(
                                embedding_status=EmbeddingConstants.EMBEDDING_STATUS_COMPLETED,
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
                            .values(
                                embedding_status=EmbeddingConstants.EMBEDDING_STATUS_FAILED
                            )
                        )

                await db.commit()

                completed = datetime.utcnow()
                elapsed = (
                    (completed - started).total_seconds() if descriptions_batch else 0
                )

                # Update run metadata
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
                    f"Embedding run complete: attempted={batch_attempted} "
                    f"succeeded={batch_succeeded} failed={batch_failed} elapsed_s={elapsed}"
                )

        except Exception as e:
            logger.error(f"Error in embedding generation task: {str(e)}")
            raise
        finally:
            await engine.dispose()
            logger.info("Async engine disposed")

    return asyncio.run(_inner())
