from dataclasses import dataclass


@dataclass(frozen=True)
class Prediction:
    country_name: str
