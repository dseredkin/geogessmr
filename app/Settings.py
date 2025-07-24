from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str | None = None
    app_host: str | None = None
    app_port: int | None = None
    app_reload: bool | None = None

    class Config:
        env_file = "../.env"
        env_file_encoding = "utf‑8"
