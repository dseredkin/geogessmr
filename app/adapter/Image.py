from dataclasses import dataclass


@dataclass(frozen=True)
class Image:
    buffer: bytearray
