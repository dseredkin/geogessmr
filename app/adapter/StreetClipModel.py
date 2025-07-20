import GeoRecognitionModel
from app.adapter.Image import Image
from app.adapter.Prediction import Prediction


# Модель Street Clip, которая предсказывает страну по фото
class StreetClipModel(GeoRecognitionModel):
    def predict(self, image: Image) -> Prediction:
        pass
