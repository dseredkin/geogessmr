from api.middleware.auth import get_current_user_id
from api.schemas.prediction import (
    PredictionRequest, PredictionResponse, MLTaskResponse, PredictionHistoryResponse
)
from di.dependencies import get_guess_geo_usecase, get_ml_task_repository, get_file_storage
from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from interface.ml_task_repository_interface import MLTaskRepositoryInterface
from model.image import Image
from service.file_storage import FileStorage
from usecase.guess_geo_use_case import GuessGeoUseCase

router = APIRouter(prefix="/prediction", tags=["Prediction"])


@router.post("/predict", response_model=PredictionResponse)
async def predict_country_async(
        file: UploadFile = File(...),
        user_id: int = Depends(get_current_user_id),
        guess_geo_usecase: GuessGeoUseCase = Depends(get_guess_geo_usecase),
        file_storage: FileStorage = Depends(get_file_storage)
):
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        image_data = await file.read()

        file_id = file_storage.save_image(image_data, file.filename)

        image_from_storage = file_storage.get_image(file_id)

        image = Image(
            id=file_id,
            data=image_from_storage
        )

        country = guess_geo_usecase.execute(user_id, image)

        return PredictionResponse(
            id=0,
            country_name=country.name,
            confidence=None
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error processing image")


@router.get("/history", response_model=PredictionHistoryResponse)
async def get_prediction_history(
        user_id: int = Depends(get_current_user_id),
        ml_task_repo: MLTaskRepositoryInterface = Depends(get_ml_task_repository)
):
    try:
        tasks = ml_task_repo.get_by_user_id(user_id)

        task_responses = []
        for task in tasks:
            prediction_response = None
            if task.result:
                prediction_response = PredictionResponse(
                    id=task.result.id if hasattr(task.result, 'id') else 0,
                    country_name=task.result.country_name,
                    confidence=getattr(task.result, 'confidence', None)
                )

            task_response = MLTaskResponse(
                id=task.id,
                user_id=task.user_id,
                image_id=task.image_id,
                model_name=task.model_name,
                status=task.status.name,
                created_at=task.created_at,
                result=prediction_response
            )
            task_responses.append(task_response)

        return PredictionHistoryResponse(tasks=task_responses)

    except Exception as e:
        raise HTTPException(status_code=500, detail="Error retrieving prediction history")
