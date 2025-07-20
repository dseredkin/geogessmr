from dataclasses import dataclass, field


@dataclass(frozen=True)
class Prediction:
    country_name: str
