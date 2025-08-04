from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str | None = None
    app_host: str | None = None
    app_port: int | None = None
    app_reload: bool | None = None

    postgres_user: str = "postgres"
    postgres_password: str = "password"
    postgres_db: str = "mlservice"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    default_admin_password: str = "admin123!"
    default_user_password: str = "user123!"

    class Config:
        env_file = "../.env"
        env_file_encoding = "utf‑8"
