"""Central configuration. Secrets come from environment variables / .env, never from source code."""
import os
from pathlib import Path
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv optional at import time
    pass


@dataclass(frozen=True)
class Settings:
    mysql_host: str
    mysql_port: int
    mysql_user: str
    mysql_password: str
    mysql_database: str
    checkpoint_db_path: str
    ollama_model: str
    ollama_base_url: str
    groq_model: str
    groq_base_url: str
    groq_timeout: float
    halal_confidence_threshold: float
    ingredient_reference_path: str
    known_halal_path: str
    typhoon_base_url: str
    typhoon_text_model: str
    reasoning_enabled: bool
    reasoning_model: str
    translation_cache_path: str
    ocr_cache_path: str
    translation_timeout: float
    allowed_image_extensions: tuple
    max_image_bytes: int


def get_settings() -> Settings:
    return Settings(
        mysql_host=os.getenv("MYSQL_HOST", "localhost"),
        mysql_port=int(os.getenv("MYSQL_PORT", "3306")),
        mysql_user=os.getenv("MYSQL_USER", "root"),
        mysql_password=os.getenv("MYSQL_PASSWORD", ""),
        mysql_database=os.getenv("MYSQL_DATABASE", "halalinsight_db"),
        checkpoint_db_path=os.getenv("CHECKPOINT_DB_PATH", "checkpoints.sqlite"),
        ollama_model=os.getenv("OLLAMA_MODEL", "phi3"),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        # Recommendation LLM: Groq first (needs GROQ_API_KEY), Ollama is the offline backup
        groq_model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        groq_base_url=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
        groq_timeout=float(os.getenv("GROQ_TIMEOUT", "20")),
        halal_confidence_threshold=float(os.getenv("HALAL_CONFIDENCE_THRESHOLD", "0.60")),
        typhoon_base_url=os.getenv("TYPHOON_BASE_URL", "https://api.opentyphoon.ai/v1"),
        typhoon_text_model=os.getenv("TYPHOON_TEXT_MODEL", "typhoon-v2.5-30b-a3b-instruct"),
        # LLM ingredient reasoning (workflow/reasoning.py); set REASONING_ENABLED=0 to use the rules only
        reasoning_enabled=os.getenv("REASONING_ENABLED", "1").strip().lower() not in ("0", "false", "no"),
        reasoning_model=os.getenv("REASONING_MODEL", os.getenv("TYPHOON_TEXT_MODEL", "typhoon-v2.5-30b-a3b-instruct")),
        translation_cache_path=os.getenv(
            "TRANSLATION_CACHE_PATH", str(Path(__file__).parent / ".cache" / "translations.json")),
        ocr_cache_path=os.getenv("OCR_CACHE_PATH", str(Path(__file__).parent / ".cache" / "ocr.json")),
        translation_timeout=float(os.getenv("TRANSLATION_TIMEOUT", "60")),
        ingredient_reference_path=os.getenv(
            "INGREDIENT_REFERENCE_PATH",
            str(Path(__file__).parent / "reference" / "ingredient_reference.csv")),
        known_halal_path=os.getenv(
            "KNOWN_HALAL_PATH", str(Path(__file__).parent / "reference" / "known_halal.csv")),
        allowed_image_extensions=(".jpg", ".jpeg", ".png", ".webp"),
        max_image_bytes=int(os.getenv("MAX_IMAGE_BYTES", str(15 * 1024 * 1024))),
    )
