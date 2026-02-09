from pydantic import BaseModel


class BaseResponse(BaseModel):
    message: str
    data: dict | list | None = None
