class Constants:
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_POOL_RECYCLE: int = 3600
    DATABASE_POOL_TIMEOUT: int = 30
    DATABASE_ECHO: bool = False


class MiddlewareConstants:
    PUBLIC_PATHS: list = [
        "/api/v1/auth/login",
        "/api/v1/auth/refresh-token",
        "/health",
        "/health/database",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/favicon.ico",
    ]
    # Requests whose path starts with any of these prefixes bypass auth.
    # UI pages serve HTML shells; auth is handled client-side via localStorage JWT.
    PUBLIC_PREFIXES: list = [
        "/ui",
        "/static",
    ]


class RoleConstants:
    ADMIN: str = "admin"
    USER: str = "user"


class EmbeddingConstants:
    BATCH_SIZE: int = 50
    MODEL_NAME = "sentence-transformers/multi-qa-mpnet-base-cos-v1"
    MODEL_DIMENSIONS = 768

    HIGHLIGHT_FIELDS = [
        "Type",
        "Brand",
        "Color",
        "Warranty",
        "Cable Type",
        "Output Ampere",
        "Cable Length (m)",
        "Compatible model",
        "Detachable Cable",
        "Connectors",
        "Material",
    ]

    SKIP_VALUES = {"", "NA", "N/A", "NONE", "NULL", "NAN"}

    EMBEDDING_STATUS_PENDING = "pending"
    EMBEDDING_STATUS_PROCESSING = "processing"
    EMBEDDING_STATUS_COMPLETED = "completed"
    EMBEDDING_STATUS_FAILED = "failed"


# Initial chat suggestions sent to clients over WebSocket on connect
INITIAL_CHAT_SUGGESTIONS_USER = (
    "Hi! I can help you search for charging accessories. Try:\n\n"
    '• "fast charger for OnePlus"\n'
    '• "Type C cable under ₹200"\n'
    '• "65W GaN wall charger"\n'
    '• "products with more than 70% discount"\n'
    '• "braided cable above 4 star rating"\n'
    '• "charger between ₹300 and ₹600"\n\n'
    "Just type your query naturally!"
)

INITIAL_CHAT_SUGGESTIONS_ADMIN = INITIAL_CHAT_SUGGESTIONS_USER.replace("Hi!", "Admin!")
