import logging
from io import BytesIO
from typing import List

import torch
from PIL import Image as PILImage
from interface.geo_recognition_interface import GeoRecognitionInterface
from model.image import Image
from model.prediction import Prediction
from transformers import CLIPProcessor, CLIPModel

logger = logging.getLogger(__name__)


class StreetClipAdapter(GeoRecognitionInterface):
    _model = None
    _processor = None

    @classmethod
    def _get_model(cls):
        if cls._model is None or cls._processor is None:
            logger.info("Loading StreetCLIP model and processor...")
            cls._model = CLIPModel.from_pretrained(
                "geolocal/StreetCLIP",
                trust_remote_code=False,
                local_files_only=False,
                use_safetensors=True,
            )
            cls._processor = CLIPProcessor.from_pretrained(
                "geolocal/StreetCLIP",
                trust_remote_code=False,
                local_files_only=False,
            )
            logger.info("StreetCLIP model and processor loaded successfully")
        return cls._model, cls._processor

    def predict(self, image: Image, choices: List[str]) -> Prediction:
        logger.info(f"Starting prediction with {len(choices)} choices: {choices}")

        if not image or not image.data:
            logger.error("Image data is empty")
            raise ValueError("Image data is empty")
        if not choices or not isinstance(choices, list) or not all(isinstance(c, str) for c in choices):
            logger.error(f"Invalid choices: {choices}")
            raise ValueError("Choices must be a non-empty list of strings")

        logger.info(f"Image data size: {len(image.data)} bytes")

        model, processor = self._get_model()
        logger.info("Converting image data to PIL image...")
        pil_image = PILImage.open(BytesIO(image.data)).convert("RGB")
        logger.info(f"PIL image size: {pil_image.size}")

        logger.info("Processing inputs for CLIP model...")
        inputs = processor(text=choices, images=pil_image, return_tensors="pt", padding=True)

        logger.info("Running inference...")
        with torch.no_grad():
            outputs = model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)
            best_idx = probs.argmax(dim=1).item()
            best_location = choices[best_idx]

        logger.info(f"Prediction completed: {best_location} (confidence: {probs[0][best_idx].item():.4f})")
        return Prediction(location_name=best_location)
