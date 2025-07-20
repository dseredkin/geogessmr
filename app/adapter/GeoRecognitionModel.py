from abc import ABC, abstractmethod

from app.adapter.Image import Image
from app.adapter.Prediction import Prediction


# Любая модель для определения местоположения должна реализовать этот абстрактный класс
class GeoRecognitionModel(ABC):

    # Метод должен возвращать название страны для входящих данных
    @abstractmethod
    def predict(self, image: Image) -> Prediction:
        pass
