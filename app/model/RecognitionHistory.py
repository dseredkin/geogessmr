from dataclasses import dataclass

from app.model.RecognitionHistoryItem import RecognitionHistoryItem


@dataclass(frozen=True)
class RecognitionHistory:
    items: list[RecognitionHistoryItem]
