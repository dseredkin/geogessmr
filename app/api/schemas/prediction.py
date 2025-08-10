from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    image_data: str = Field(..., description="Image in base64 format")


class PredictionResponse(BaseModel):
    id: int = Field(..., description="Prediction ID")
    country_name: str = Field(..., description="Country name")
    confidence: Optional[float] = Field(None, description="Prediction confidence")


class MLTaskResponse(BaseModel):
    id: int = Field(..., description="Task ID")
    user_id: int = Field(..., description="User ID")
    image_id: str = Field(..., description="Image ID")
    model_name: str = Field(..., description="Model name")
    status: str = Field(..., description="Task status")
    created_at: datetime = Field(..., description="Creation time")
    result: Optional[PredictionResponse] = Field(None, description="Prediction result")


class PredictionHistoryResponse(BaseModel):
    tasks: list[MLTaskResponse] = Field(..., description="Prediction task history")


class PredictionEnqueueResponse(BaseModel):
    task_id: int = Field(..., description="Task ID")
    status: Literal["queued"] = Field(..., description="Queueing status")
    message: str = Field(..., description="Message")
