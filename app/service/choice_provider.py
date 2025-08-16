from pathlib import Path
from typing import List


class ChoiceProvider:
    def __init__(self, file_path: str = "/app/resources/GeoChoices.txt"):
        self._file_path = Path(file_path)
        self._choices_cache: List[str] | None = None

    def get_choices(self) -> List[str]:
        if self._choices_cache is not None:
            return self._choices_cache

        if not self._file_path.exists():
            self._choices_cache = []
            return self._choices_cache

        with self._file_path.open("r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines()]

        seen = set()
        deduped: List[str] = []
        for name in lines:
            if not name:
                continue
            if name in seen:
                continue
            seen.add(name)
            deduped.append(name)

        self._choices_cache = deduped
        return self._choices_cache
