import os
import uuid
from pathlib import Path


class FileStorage:
    def __init__(self, storage_path: str | None = None):
        resolved_path = storage_path or os.getenv("IMAGES_STORAGE_PATH", "/app/storage/images")
        self._storage_path = Path(resolved_path)
        self._storage_path.mkdir(parents=True, exist_ok=True)

    def save_image(self, file_data: bytes, original_filename: str = None) -> str:
        file_id = str(uuid.uuid4())

        if original_filename:
            file_extension = Path(original_filename).suffix.lower()
            if file_extension not in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
                file_extension = ".jpg"
        else:
            file_extension = ".jpg"

        filename = f"{file_id}{file_extension}"
        file_path = self._storage_path / filename

        with open(file_path, "wb") as f:
            f.write(file_data)

        return file_id

    def get_image(self, file_id: str) -> bytes:
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            file_path = self._storage_path / f"{file_id}{ext}"
            if file_path.exists():
                with open(file_path, "rb") as f:
                    return f.read()

        raise FileNotFoundError(f"Image with id {file_id} not found")

    def delete_image(self, file_id: str) -> bool:
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            file_path = self._storage_path / f"{file_id}{ext}"
            if file_path.exists():
                file_path.unlink()
                return True
        return False

    def exists(self, file_id: str) -> bool:
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            file_path = self._storage_path / f"{file_id}{ext}"
            if file_path.exists():
                return True
        return False
