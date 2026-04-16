"""
Flask configuration for Placement Management System
"""

import os
from pathlib import Path
from typing import Optional, Union


def load_dotenv(dotenv_path: Optional[Union[str, os.PathLike]] = None) -> None:
    """
    Minimal local .env loader (no external dependency).
    Only sets variables that aren't already present in the environment.
    """
    if dotenv_path:
        path = Path(dotenv_path)
    else:
        # Prefer env next to this file, but also support repo-root `.env`.
        path = Path(__file__).resolve().parent / ".env"
        if not path.exists():
            path = Path(__file__).resolve().parent.parent / ".env"

    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


# Allow local runs to pick up Placement-Portal/.env automatically.
load_dotenv()


class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    
    # MySQL Database Configuration
    MYSQL_CONFIG = {
        "host": os.getenv("DB_HOST", "localhost"),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", "change-me"),
        "database": os.getenv("DB_NAME", "placement_system"),
        "port": int(os.getenv("DB_PORT", "3306")),
        'use_unicode': True,
        "charset": "utf8mb4",
        "autocommit": True,
    }

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    # Vercel production database settings
    MYSQL_CONFIG = {
        "host": os.getenv("DB_HOST", "localhost"),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", "change-me"),
        "database": os.getenv("DB_NAME", "placement_system"),
        "port": int(os.getenv("DB_PORT", "3306")),
        'use_unicode': True,
        "charset": "utf8mb4",
        "autocommit": True,
    }

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
