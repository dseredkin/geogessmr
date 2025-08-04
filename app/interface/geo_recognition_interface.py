from abc import ABC, abstractmethod

from model.image import Image
from model.prediction import Prediction


# Любая модель для определения местоположения должна реализовать этот абстрактный класс
class GeoRecongitionInterface(ABC):

    # Метод должен возвращать название страны для входящих данных
    @abstractmethod
    def predict(self, image: Image) -> Prediction:
        pass
