from pydantic import BaseModel, Field
from typing import Dict, List, Any, Union


class BaseResponse(BaseModel):
    message: str = Field(..., min_length=1, description="Response message")
    data: Union[Dict[str, Any], List[Any], None] = Field(
        None, description="Response data"
    )
