from typing import Sequence

from pydantic import BaseModel, EmailStr, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseModel):
    suser_email: str = 'admin@gmail.pl'
    suser_pass: str = 'admin'
    suser_surname: str = 'John'
    suser_name: str = 'Doe'
    suser_patronymic: str | None = None

    admin_panel_title: str = 'Admin Panel'


class DbSettings(BaseModel):
    host: str = 'localhost'
    port: int = 5432
    user: str = 'postgres'
    password: str = 'postgres'
    name: str = 'db'

    @property
    def url_async(self) -> str:
        return f'postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}'


class EmailSettings(BaseModel):
    username: str = 'morgun2282@gmail.com'
    password: SecretStr = SecretStr('ofkg gdwn gvma phpq')
    from_: EmailStr = 'morgun2282@gmail.com'
    port: int = 587
    server: str = 'smtp.gmail.com'
    from_name: str = 'App'
    tls: bool = True
    ssl: bool = False


class CORSSettings(BaseModel):
    allow_origins: Sequence[str] = ('*',)
    allow_credentials: bool = True
    allow_methods: Sequence[str] = ('*',)
    allow_headers: Sequence[str] = ('*',)


class FApiSettings(BaseModel):
    title: str = "API"
    version: str = "0.0.1"
    description: str = """
### Key Features:
- **User Management**:
    - Create, update, and delete user accounts.
    - Fetch user profiles and manage user data.
- **Authentication**:
    - Secure sign-up and sign-in using hashed passwords and JWT token-based authentication.
    - Retrieve current user data through token verification.

Each endpoint is designed with scalability in mind, ensuring a smooth integration experience for developers."""
    redoc_url: str | None = None


class FilesSettings(BaseModel):
    max_size: int = 4_194_304  # 4MB
    supported_file_types: dict[str, str] = {
        'image/png': 'png',
        'image/jpeg': 'jpg',
    }


class RedisSettings(BaseModel):
    host: str = "localhost"
    port: int = 6379
    ttl: int = 300
    decode_responses: bool = True


class SecuritySettings(BaseModel):
    secret_key: SecretStr = SecretStr(
        'c46fa2c3f4d959c236d654bda3fff07c48b3f534537fc75f81ae4f85685b4577')
    algorithm: str = 'HS256'
    access_expire_minutes: float = 15.0
    refresh_expire_days: float = 20.0


class S3Settings(BaseModel):
    bucket_name: str = "test-bucket"
    aws_access_key_id: str = 'minioadmin'
    aws_secret_access_key: str = "minioadmin"
    endpoint_url: str = 'http://localhost:9000'


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8',
                                      env_nested_delimiter='__')

    app: AppSettings = AppSettings()
    cors: CORSSettings = CORSSettings()
    db: DbSettings = DbSettings()
    email: EmailSettings = EmailSettings()
    f_api: FApiSettings = FApiSettings()
    files: FilesSettings = FilesSettings()
    redis: RedisSettings = RedisSettings()
    security: SecuritySettings = SecuritySettings()
    s3: S3Settings = S3Settings()


settings = Settings()
