from typing import Optional
import asyncio
import json
import logging

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.core.constants import EmbeddingConstants
from app.models.embedding_model import EmbeddingModels
from app.models.product_descriptions import ProductDescriptions
from app.models.product_embeddings import ProductEmbeddings
from app.models.products import Products
from app.utils.auth import decode_access_token, is_token_blacklisted
from app.utils.embedding_utils import EmbeddingUtils
from app.utils.chat_utils import parse_query_filters, relevance_label, discount_label

logger = logging.getLogger(__name__)


# model cache shared across service instances
_model_cache: dict = {}
_model_cache_lock = asyncio.Lock()


async def _get_cached_model(model_name: str):
    if model_name not in _model_cache:
        async with _model_cache_lock:
            if model_name not in _model_cache:
                loop = asyncio.get_event_loop()
                model = await loop.run_in_executor(
                    None, EmbeddingUtils.get_embedding_model, model_name
                )
                _model_cache[model_name] = model
    return _model_cache[model_name]


class ChatService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def authenticate_websocket(self, token: str):
        """Authenticate websocket connection using token from query param."""
        if not token:
            logger.debug("No token provided for websocket authentication")
            return None

        try:
            payload = decode_access_token(token)
        except Exception as exc:
            logger.info("Token decode failed: %s", exc)
            return None

        jti = payload.get("jti")
        username = payload.get("sub")
        if not username:
            logger.info("Token payload missing subject (sub)")
            return None

        try:
            # `get_db_session` yields an async generator; use manual async generator handling

            try:
                if jti and await is_token_blacklisted(jti, self.db):
                    logger.info("Token jti is blacklisted: %s", jti)
                    return None

                result = await self.db.execute(
                    select(User).where(User.username == username)
                )
                user = result.scalar_one_or_none()
                if not user or user.deleted_at is not None:
                    logger.info("User not found or inactive for username: %s", username)
                    return None
                logger.debug("Websocket authenticated user: %s", username)
                return user
            except Exception as exc:
                logger.exception(
                    "Database error during websocket authentication: %s", exc
                )
                return None
        except Exception as exc:
            logger.exception("Error during websocket authentication: %s", exc)
            return None

    # parsing moved to app.utils.chat_utils.parse_query_filters

    async def semantic_search(
        self,
        db: AsyncSession,
        query_text: str,
        model_name: str,
        model_id,
        filters: dict,
        top_k: int = 5,
    ) -> list[dict]:
        model = await _get_cached_model(model_name)
        loop = asyncio.get_event_loop()

        # ── encode query ──────────────────────────────────────────────────────
        # multi-qa-mpnet: encode without model-side normalisation, then L2-norm
        # client-side so the stored vectors (normalised at index time) align.
        if model_name == EmbeddingConstants.MODEL_NAME:
            raw = await loop.run_in_executor(
                None,
                lambda: model.encode(
                    [query_text], convert_to_numpy=True, normalize_embeddings=False
                )[0],
            )
            raw = np.nan_to_num(np.array(raw, dtype=float))
            norm = np.linalg.norm(raw)
            query_embedding = (raw / norm) if norm != 0 else raw
        else:
            query_embedding = await loop.run_in_executor(
                None,
                lambda: model.encode(
                    [query_text], convert_to_numpy=True, normalize_embeddings=True
                )[0],
            )

        # ── pgvector ORM cosine-distance query ───────────────────────────────
        # .cosine_distance() is a pgvector-sqlalchemy column operator.
        # It accepts a plain Python list and handles wire encoding automatically —
        # no register_vector, no bindparam type_, no raw SQL needed.
        query_vec = query_embedding.tolist()
        distance_col = ProductEmbeddings.embedding_vector.cosine_distance(
            query_vec
        ).label("distance")

        stmt = (
            select(
                ProductDescriptions,
                Products.url,
                distance_col,
            )
            .join(
                ProductEmbeddings,
                ProductEmbeddings.product_description_id == ProductDescriptions.id,
            )
            .join(Products, Products.id == ProductDescriptions.product_id)
            .where(
                ProductEmbeddings.embedding_model_id == model_id,
                ProductDescriptions.deleted_at.is_(None),
                Products.deleted_at.is_(None),
            )
        )

        if filters.get("max_price") is not None:
            stmt = stmt.where(ProductDescriptions.price <= filters["max_price"])
        if filters.get("min_price") is not None:
            stmt = stmt.where(ProductDescriptions.price >= filters["min_price"])
        if filters.get("min_discount") is not None:
            stmt = stmt.where(
                ProductDescriptions.discount_percent >= filters["min_discount"]
            )
        if filters.get("min_rating") is not None:
            stmt = stmt.where(ProductDescriptions.rating >= filters["min_rating"])

        stmt = stmt.order_by(distance_col).limit(top_k)

        result = await db.execute(stmt)
        rows = result.all()

        products = []
        for pd_row, url, distance in rows:
            highlights = pd_row.highlights or {}
            if isinstance(highlights, str):
                try:
                    highlights = json.loads(highlights)
                except Exception:
                    highlights = {}

            similarity = round(1 - float(distance), 4) if distance is not None else None

            products.append(
                {
                    "id": str(pd_row.id),
                    "name": pd_row.name,
                    "price": float(pd_row.price) if pd_row.price is not None else None,
                    "discount_percent": int(pd_row.discount_percent)
                    if pd_row.discount_percent is not None
                    else None,
                    "rating": float(pd_row.rating)
                    if pd_row.rating is not None
                    else None,
                    "rating_count": int(pd_row.rating_count)
                    if pd_row.rating_count is not None
                    else None,
                    "review_count": int(pd_row.review_count)
                    if pd_row.review_count is not None
                    else None,
                    "url": url,
                    "highlights": highlights,
                    "similarity": similarity,
                }
            )

        return products

    # label helpers moved to app.utils.chat_utils

    def format_search_response(
        self, products: list[dict], query: str, filters: dict
    ) -> str:
        if not products:
            return (
                "😕 No products found matching your query"
                + (
                    " with the applied filters"
                    if any(
                        v is not None
                        for v in [
                            filters.get("max_price"),
                            filters.get("min_price"),
                            filters.get("min_discount"),
                            filters.get("min_rating"),
                        ]
                    )
                    else ""
                )
                + ". Try a different search!"
            )

        filter_parts = []
        if filters.get("max_price"):
            filter_parts.append(f"under ₹{int(filters['max_price'])}")
        if filters.get("min_price"):
            filter_parts.append(f"above ₹{int(filters['min_price'])}")
        if filters.get("min_discount"):
            filter_parts.append(f"{filters['min_discount']}%+ discount")
        if filters.get("min_rating"):
            filter_parts.append(f"{filters['min_rating']}+ rating")

        filter_str = f" *(filtered: {', '.join(filter_parts)})*" if filter_parts else ""

        lines = [
            f"🔍 **Search results for:** _{query}_{filter_str}",
            f"📦 Found **{len(products)}** product(s)\n",
        ]

        for i, p in enumerate(products, 1):
            name = p["name"] or "Unknown Product"
            price = f"₹{int(p['price'])}" if p["price"] else "N/A"
            discount = (
                discount_label(p["discount_percent"]) if p["discount_percent"] else "—"
            )
            rating = f"{p['rating']} ⭐" if p["rating"] else "No rating"
            reviews = f"{p['review_count']} reviews" if p["review_count"] else ""
            ratings_count = (
                f"({p['rating_count']} ratings)" if p["rating_count"] else ""
            )
            relevance = relevance_label(p["similarity"])
            score = p["similarity"]

            hl = p.get("highlights") or {}
            specs = []
            for field in [
                "Type",
                "Cable Type",
                "Output Ampere",
                "Warranty",
                "Connectors",
                "Cable Length (m)",
                "Compatible model",
            ]:
                val = hl.get(field, "")
                if val and str(val).strip().upper() not in {"", "NA", "N/A", "NONE"}:
                    specs.append(f"{field}: {val}")

            spec_str = " | ".join(specs[:4]) if specs else ""

            lines.append(f"{'─' * 40}")
            lines.append(f"**{i}. {name[:90]}**")
            lines.append(f"   💰 Price: {price}   🏷️ Discount: {discount}")

            if p["rating"] or p["review_count"]:
                social = f"   ⭐ {rating}"
                if ratings_count:
                    social += f" {ratings_count}"
                if reviews:
                    social += f"  💬 {reviews}"
                lines.append(social)

            if spec_str:
                lines.append(f"   🔧 {spec_str}")

            lines.append(f"   📊 Relevance: {relevance} (score: {score:.3f})")

            if p.get("url"):
                lines.append(f"   🔗 {p['url']}")

            lines.append("")

        return "\n".join(lines)

    async def get_active_embedding_model(
        self, db: AsyncSession
    ) -> Optional[EmbeddingModels]:
        result = await db.execute(
            select(EmbeddingModels).where(EmbeddingModels.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def handle_search_message(self, msg: str, db: AsyncSession) -> str:
        try:
            filters = parse_query_filters(msg)
            clean_query = filters["clean_query"]

            embedding_model_record = await self.get_active_embedding_model(db)
            if not embedding_model_record:
                return "⚠️ Search is temporarily unavailable (no embedding model configured)."

            products = await self.semantic_search(
                db=db,
                query_text=clean_query,
                model_name=embedding_model_record.embedding_model_name,
                model_id=embedding_model_record.id,
                filters=filters,
                top_k=filters["top_k"],
            )

            return self.format_search_response(products, msg, filters)

        except Exception as e:
            logger.exception(f"Search error: {e}")
            return "⚠️ Something went wrong while searching. Please try again."
