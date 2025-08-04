from abc import ABC, abstractmethod

from model.image import Image
from model.prediction import Prediction


class GeoRecognitionInterface(ABC):

    @abstractmethod
    def predict(self, image: Image) -> Prediction:
        pass
