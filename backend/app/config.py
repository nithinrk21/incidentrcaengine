from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigError(RuntimeError):
    """Raised when required configuration is missing."""


@dataclass(frozen=True)
class Settings:
    app_name: str
    cognodb_uri: str
    cognodb_username: str
    cognodb_password: str


def get_settings() -> Settings:
    load_dotenv()
    uri = os.getenv("COGNODB_URI", "").strip()
    username = os.getenv("COGNODB_USERNAME", "").strip()
    password = os.getenv("COGNODB_PASSWORD", "").strip()

    missing = [
        name
        for name, value in (
            ("COGNODB_URI", uri),
            ("COGNODB_USERNAME", username),
            ("COGNODB_PASSWORD", password),
        )
        if not value
    ]

    if missing:
        raise ConfigError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    return Settings(
        app_name="IncidentGraph API",
        cognodb_uri=uri,
        cognodb_username=username,
        cognodb_password=password,
    )
