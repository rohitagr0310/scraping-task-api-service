"""
Enums for the models.
"""

from sqlalchemy.dialects.postgresql import ENUM

run_type_enum = ENUM("fresh", "fallback", name="run_type")
activity_type_enum = ENUM(
    "FIELD_MISSING", "PRODUCT_NOT_FOUND", name="activity_type_enum"
)
scraping_tool_enum = ENUM(
    "BEAUTIFULSOUP", "SCRAPY", "PLAYWRIGHT", "SELENIUM", "MANUAL", name="scraping_tool"
)
user_role_enum = ENUM("admin", "user", name="user_role")
embedding_status_enum = ENUM(
    "pending", "processing", "completed", "failed", name="embedding_status"
)
