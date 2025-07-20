from app.adapter.GeoRecognitionModel import GeoRecognitionModel
from app.adapter.Image import Image
from app.model.Country import Country


class GuessGeoUseCase:
    def __init__(self, model: GeoRecognitionModel):
        self.__model = model

    def execute(self, image: Image) -> Country:
        result = self.__model.predict(image=image).country_name
        return Country(result)
