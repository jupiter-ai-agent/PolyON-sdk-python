"""PolyON Platform SDK for Python.

Automatically loads PRC-injected environment variables into typed config objects.
"""

from .config import Config, load, AuthConfig, DatabaseConfig, StorageConfig

__version__ = "0.1.0"
__all__ = ["Config", "load", "AuthConfig", "DatabaseConfig", "StorageConfig"]
