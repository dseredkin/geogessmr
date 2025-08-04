from dataclasses import dataclass

from model.RecognitionHistoryItem import RecognitionHistoryItem


@dataclass(frozen=True)
class RecognitionHistory:
    items: list[RecognitionHistoryItem]
