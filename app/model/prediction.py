from dataclasses import dataclass


@dataclass(frozen=True)
class Prediction:
    location_name: str
