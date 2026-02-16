"""
Centralized API response definitions for OpenAPI documentation.
This approach is used in production environments to maintain DRY principles
while providing comprehensive Swagger documentation.
"""

from app.schemas.base_schemas import (
    UnauthorizedResponse,
    InternalServerErrorResponse,
    NotFoundResponse,
    ForbiddenResponse,
    ValidationErrorResponse,
)


# Common response configurations that can be reused across endpoints
COMMON_RESPONSES = {
    401: {
        "model": UnauthorizedResponse,
        "description": "Unauthorized - Invalid or missing authentication token",
    },
    500: {
        "model": InternalServerErrorResponse,
        "description": "Internal Server Error - Unexpected server error occurred",
    },
}

VALIDATION_RESPONSES = {
    422: {
        "model": ValidationErrorResponse,
        "description": "Validation Error - Invalid request data",
    },
}

NOT_FOUND_RESPONSES = {
    404: {
        "model": NotFoundResponse,
        "description": "Not Found - Resource does not exist",
    },
}

ADMIN_RESPONSES = {
    **VALIDATION_RESPONSES,
    **COMMON_RESPONSES,
    403: {
        "model": ForbiddenResponse,
        "description": "Forbidden - Admin access required",
    },
}


# Combine for authenticated admin endpoints with validation
ADMIN_CRUD_RESPONSES = {
    **ADMIN_RESPONSES,
    **VALIDATION_RESPONSES,
    **NOT_FOUND_RESPONSES,
}

# For public endpoints
PUBLIC_RESPONSES = {
    **VALIDATION_RESPONSES,
    500: COMMON_RESPONSES[500],
}
