from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_base_url: str

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        values = {
            "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", "").strip(),
            "LANGFUSE_PUBLIC_KEY": os.getenv("LANGFUSE_PUBLIC_KEY", "").strip(),
            "LANGFUSE_SECRET_KEY": os.getenv("LANGFUSE_SECRET_KEY", "").strip(),
            "LANGFUSE_BASE_URL": os.getenv(
                "LANGFUSE_BASE_URL", "http://localhost:3000"
            ).strip(),
        }
        missing = [name for name, value in values.items() if not value]
        if missing:
            raise ValueError(
                "Missing required environment variables: " + ", ".join(missing)
            )

        base_url = values["LANGFUSE_BASE_URL"].rstrip("/")
        parsed = urlparse(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(
                "LANGFUSE_BASE_URL must be an absolute http(s) URL "
                "(for example http://localhost:3000)."
            )

        return cls(
            openai_api_key=values["OPENAI_API_KEY"],
            openai_model=os.getenv("OPENAI_MODEL", "gpt-5.6-sol").strip()
            or "gpt-5.6-sol",
            langfuse_public_key=values["LANGFUSE_PUBLIC_KEY"],
            langfuse_secret_key=values["LANGFUSE_SECRET_KEY"],
            langfuse_base_url=base_url,
        )
