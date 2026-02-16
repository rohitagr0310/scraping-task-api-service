from pydantic import BaseModel, Field, ConfigDict
from typing import Any, List, Dict


class BaseResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"message": "Operation successful", "data": {"key": "value"}}]
        }
    )

    message: str = Field(..., min_length=1, description="Response message")
    data: Any = Field(None, description="Response data")


class ValidationErrorResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Validation error",
                    "data": {"errors": []},
                }
            ]
        }
    )

    message: str = Field(..., description="Error message")
    data: Dict[str, List[Dict[str, Any]]] = Field(..., description="Validation errors")


class NotFoundResponse(BaseModel):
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

    message: str = Field(..., description="Error message")
    data: Any = Field(None, description="Additional data (if any)")


class InternalServerErrorResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Internal server error",
                    "data": None,
                }
            ]
        }
    )

    message: str = Field(..., description="Error message")
    data: Any = Field(None, description="Additional data (if any)")


class UnauthorizedResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Unauthorized",
                    "data": None,
                }
            ]
        }
    )

    message: str = Field(..., description="Error message")
    data: Any = Field(None, description="Additional data (if any)")


class ForbiddenResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Forbidden",
                    "data": None,
                }
            ]
        }
    )

    message: str = Field(..., description="Error message")
    data: Any = Field(None, description="Additional data (if any)")
