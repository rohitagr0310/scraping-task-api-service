from sentence_transformers import SentenceTransformer
import json
import pandas as pd
import logging
from app.core.constants import EmbeddingConstants

logger = logging.getLogger(__name__)

# Global model cache — keyed by model name, loaded once per worker process
_embedding_models = {}


class EmbeddingUtils:
    """Utility class for handling embedding model loading and rich text construction from product data."""

    @staticmethod
    def get_embedding_model(model_name: str) -> SentenceTransformer:
        """Get or create the embedding model instance."""
        if model_name not in _embedding_models:
            logger.info(f"Loading sentence transformer model: {model_name}")
            _embedding_models[model_name] = SentenceTransformer(model_name)
            logger.info(f"Model {model_name} loaded successfully")
        return _embedding_models[model_name]

    @staticmethod
    def _parse_highlights(raw) -> dict:
        """Safely parse the highlights JSON column into a dict."""
        if pd.isna(raw) or raw == "":
            return {}
        try:
            return json.loads(str(raw))
        except (json.JSONDecodeError, TypeError):
            return {}

    @classmethod
    def build_rich_text(cls, row: pd.Series) -> str:
        """
        Converts one product row into a clean, semantically rich text for embedding.
        """
        hl = cls._parse_highlights(row.get("highlights"))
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
                price / (1 - disc / 100)
                if pd.notna(price) and price and disc < 100
                else None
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
