from typing import Optional, Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Error description")
    error_code: Optional[str] = Field(None, description="Error code")
    timestamp: Optional[str] = Field(None, description="Error timestamp")


class SuccessResponse(BaseModel):
    message: str = Field(..., description="Success message")
    data: Optional[Any] = Field(None, description="Response data")
