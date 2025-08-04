from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str | None = None
    app_host: str | None = None
    app_port: int | None = None
    app_reload: bool | None = None

    postgres_user: str | None = None
    postgres_password: str | None = None
    postgres_db: str | None = None
    postgres_host: str | None = None
    postgres_port: int | None = None

    default_admin_password: str | None = None
    default_user_password: str | None = None

    jwt_secret_key: str | None = None
    jwt_algorithm: str | None = None
    jwt_expire_minutes: int | None = None


    class Config:
        env_file = "../.env"
        env_file_encoding = "utf‑8"
