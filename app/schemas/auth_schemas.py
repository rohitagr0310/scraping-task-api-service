from typing import Optional
from pydantic import BaseModel, Field


class Token(BaseModel):
    access_token: str = Field(..., min_length=1, description="JWT access token")
    token_type: str = Field("bearer", description="Token type")


class TokenData(BaseModel):
    username: Optional[str] = Field(
        None, min_length=1, max_length=50, description="Username"
    )


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50, description="User username")
    password: str = Field(..., min_length=1, description="User password")


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=1, description="Refresh token")
