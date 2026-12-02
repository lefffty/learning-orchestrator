from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    driver_name: str
    username: str
    password: str
    host: str
    port: int
    database_name: str
    test_database_name: str
    jwt_secret_key: str

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="APP_", env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def db_uri(self):
        return "{}://{}:{}@{}:{}/{}".format(
            self.driver_name,
            self.username,
            self.password,
            self.host,
            self.port,
            self.database_name,
        )

    @property
    def test_db_uri(self):
        return "{}://{}:{}@{}:{}/{}".format(
            self.driver_name,
            self.username,
            self.password,
            self.host,
            self.port,
            self.test_database_name,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
