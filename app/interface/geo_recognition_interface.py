from abc import ABC, abstractmethod
from typing import List

from model.image import Image
from model.prediction import Prediction


class GeoRecognitionInterface(ABC):

    @abstractmethod
    def predict(self, image: Image, choices: List[str]) -> Prediction:
        pass
