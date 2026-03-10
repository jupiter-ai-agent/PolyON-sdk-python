"""PRC environment variable auto-parser."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass
class AuthConfig:
    """OIDC authentication settings from PRC auth provider."""

    issuer: str = ""
    client_id: str = ""
    client_secret: str = ""
    auth_endpoint: str = ""          # external (browser redirect)
    token_endpoint: str = ""         # internal (server-to-server)
    token_endpoint_external: str = ""
    jwks_uri: str = ""               # internal (server-to-server)
    jwks_uri_external: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.issuer and self.client_id)


@dataclass
class DatabaseConfig:
    """PostgreSQL settings from PRC database provider."""

    url: str = ""
    host: str = ""
    port: int = 5432
    database: str = ""
    user: str = ""
    password: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.url or self.host)


@dataclass
class StorageConfig:
    """S3-compatible storage settings from PRC objectStorage provider."""

    endpoint: str = ""
    bucket: str = ""
    access_key: str = ""
    secret_key: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.endpoint)


@dataclass
class CacheConfig:
    """Redis settings from PRC cache provider."""

    host: str = ""
    port: int = 6379
    db: int = 0

    @property
    def is_configured(self) -> bool:
        return bool(self.host)


@dataclass
class SearchConfig:
    """OpenSearch settings from PRC search provider."""

    endpoint: str = ""
    index_prefix: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.endpoint)


@dataclass
class DirectoryConfig:
    """LDAP settings from PRC directory provider."""

    host: str = ""
    port: int = 389
    base_dn: str = ""
    bind_dn: str = ""
    bind_password: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.host)


@dataclass
class SMTPConfig:
    """Mail settings from PRC smtp provider."""

    host: str = ""
    port: int = 587
    user: str = ""
    password: str = ""

    @property
    def is_configured(self) -> bool:
        return bool(self.host)


@dataclass
class Config:
    """All PRC-provisioned resource configurations."""

    auth: AuthConfig = field(default_factory=AuthConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    search: SearchConfig = field(default_factory=SearchConfig)
    directory: DirectoryConfig = field(default_factory=DirectoryConfig)
    smtp: SMTPConfig = field(default_factory=SMTPConfig)


def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, default)


def _env_int(key: str, default: int) -> int:
    v = os.environ.get(key)
    if v is None:
        return default
    try:
        return int(v)
    except ValueError:
        return default


def load() -> Config:
    """Load PRC environment variables into a Config object."""
    return Config(
        auth=AuthConfig(
            issuer=_env("OIDC_ISSUER"),
            client_id=_env("OIDC_CLIENT_ID"),
            client_secret=_env("OIDC_CLIENT_SECRET"),
            auth_endpoint=_env("OIDC_AUTH_ENDPOINT"),
            token_endpoint=_env("OIDC_TOKEN_ENDPOINT"),
            token_endpoint_external=_env("OIDC_TOKEN_ENDPOINT_EXTERNAL"),
            jwks_uri=_env("OIDC_JWKS_URI"),
            jwks_uri_external=_env("OIDC_JWKS_URI_EXTERNAL"),
        ),
        database=DatabaseConfig(
            url=_env("DATABASE_URL"),
            host=_env("DB_HOST", _env("PGHOST")),
            port=_env_int("DB_PORT", 5432),
            database=_env("DB_NAME", _env("PGDATABASE")),
            user=_env("DB_USER", _env("PGUSER")),
            password=_env("DB_PASSWORD", _env("PGPASSWORD")),
        ),
        storage=StorageConfig(
            endpoint=_env("S3_ENDPOINT"),
            bucket=_env("S3_BUCKET"),
            access_key=_env("S3_ACCESS_KEY", _env("AWS_ACCESS_KEY_ID")),
            secret_key=_env("S3_SECRET_KEY", _env("AWS_SECRET_ACCESS_KEY")),
        ),
        cache=CacheConfig(
            host=_env("REDIS_HOST"),
            port=_env_int("REDIS_PORT", 6379),
            db=_env_int("REDIS_DB", 0),
        ),
        search=SearchConfig(
            endpoint=_env("SEARCH_ENDPOINT"),
            index_prefix=_env("SEARCH_INDEX_PREFIX"),
        ),
        directory=DirectoryConfig(
            host=_env("LDAP_HOST"),
            port=_env_int("LDAP_PORT", 389),
            base_dn=_env("LDAP_BASE_DN"),
            bind_dn=_env("LDAP_BIND_DN"),
            bind_password=_env("LDAP_BIND_PASSWORD"),
        ),
        smtp=SMTPConfig(
            host=_env("SMTP_HOST"),
            port=_env_int("SMTP_PORT", 587),
            user=_env("SMTP_USER"),
            password=_env("SMTP_PASSWORD"),
        ),
    )
