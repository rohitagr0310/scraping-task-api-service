from pydantic import BaseModel, Field, ConfigDict
from typing import Any, Dict


class BaseResponseStructure(BaseModel):
    message: str = Field(..., min_length=1, description="Response message")
    data: Any = Field(None, description="Response data")
    metadata: Dict = Field(
        None, description="Optional metadata for pagination or additional info"
    )


class BaseResponse(BaseResponseStructure):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"message": "Operation successful", "data": {"key": "value"}}]
        }
    )


class ValidationErrorResponse(BaseResponseStructure):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Validation error",
                    "data": {
                        "errors": [
                            {"field": "field_name1", "message": "error message"},
                            {"field": "field_name2", "message": "error message"},
                        ]
                    },
                }
            ]
        }
    )


class NotFoundResponse(BaseResponseStructure):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Resource not found",
                    "data": None,
                }
            ]
        }
    )


class InternalServerErrorResponse(BaseResponseStructure):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Internal server error",
                    "data": {},
                }
            ]
        }
    )


class UnauthorizedResponse(BaseResponseStructure):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Unauthorized",
                    "data": {},
                }
            ]
        }
    )


class ForbiddenResponse(BaseResponseStructure):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Forbidden",
                    "data": {},
                }
            ]
        }
    )
