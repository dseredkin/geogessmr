from interface.geo_recognition_interface import GeoRecongitionInterface
from model.image import Image
from model.prediction import Prediction


# TODO: Внешняя модель Street Clip, которая предсказывает страну по фото, здесь приведем ее к общему
# интерфейсу для предсказаний
class StreetClipAdapter(GeoRecongitionInterface):
    def predict(self, image: Image) -> Prediction:
        pass
