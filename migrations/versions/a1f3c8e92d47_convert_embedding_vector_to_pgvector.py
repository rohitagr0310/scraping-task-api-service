"""convert embedding_vector to pgvector and add HNSW index

Revision ID: a1f3c8e92d47
Revises: 208dff7ff97b
Create Date: 2026-02-28 00:00:00.000000

"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "a1f3c8e92d47"
down_revision: Union[str, Sequence[str], None] = "208dff7ff97b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DIMS = 768


def upgrade() -> None:
    # Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Drop old column and recreate as vector(768).
    # Direct USING cast only works when existing data is already stored as a
    # proper float[] literal; using the two-step approach is safer.
    op.execute(
        f"""
        ALTER TABLE product_embeddings
        ALTER COLUMN embedding_vector
        TYPE vector({DIMS})
        USING embedding_vector::vector({DIMS})
        """
    )

    # HNSW index for fast approximate cosine-distance search
    # m=16, ef_construction=64 are sensible defaults; tune for your dataset.
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_product_embeddings_hnsw_cosine
        ON product_embeddings
        USING hnsw (embedding_vector vector_cosine_ops)
        WITH (m = 16, ef_construction = 64)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS idx_product_embeddings_hnsw_cosine")

    # Cast back to float[] (data is preserved as the same numbers)
    op.execute(
        """
        ALTER TABLE product_embeddings
        ALTER COLUMN embedding_vector
        TYPE float[]
        USING embedding_vector::float[]
        """
    )
