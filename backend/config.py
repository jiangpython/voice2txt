"""Configuration Management"""
import os
from pathlib import Path
from typing import Dict, Any
import yaml
from pydantic import BaseModel, ConfigDict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


class WhisperConfig(BaseModel):
    """Whisper model configuration"""
    model_config = ConfigDict(protected_namespaces=())
    model_size: str = "medium"
    device: str = "auto"
    compute_type: str = "float16"
    language: str = "zh"
    beam_size: int = 5
    vad_filter: bool = True


class AIModelConfig(BaseModel):
    """AI model configuration"""
    enabled: bool = True
    api_key: str = ""
    base_url: str = ""
    model: str = ""
    temperature: float = 0.7
    max_tokens: int = 4000


class ProcessingConfig(BaseModel):
    """Processing options"""
    features: Dict[str, bool] = {
        "summary": True,
        "key_points": True,
        "action_items": True,
        "meeting_minutes": True,
    }
    output_format: str = "markdown"
    auto_save: bool = True


class ServerConfig(BaseModel):
    """Server configuration"""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False


class StorageConfig(BaseModel):
    """Storage configuration"""
    model_config = ConfigDict(protected_namespaces=())
    upload_dir: str = "uploads"
    output_dir: str = "outputs"
    model_cache_dir: str = "models"
    max_file_size: int = 500


class Config:
    """Main configuration class"""

    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = BASE_DIR / config_file
        self._load_config()

    def _load_config(self):
        """Load configuration from YAML file"""
        if not self.config_file.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_file}")

        with open(self.config_file, "r", encoding="utf-8") as f:
            config_data = yaml.safe_load(f)

        # Load configurations
        self.whisper = WhisperConfig(**config_data.get("whisper", {}))
        self.processing = ProcessingConfig(**config_data.get("processing", {}))
        self.server = ServerConfig(**config_data.get("server", {}))
        self.storage = StorageConfig(**config_data.get("storage", {}))

        # Load AI model configs
        ai_models_data = config_data.get("ai_models", {})
        self.default_ai_model = ai_models_data.get("default", "deepseek")

        # Load individual AI model configs and inject API keys from environment
        self.ai_models: Dict[str, AIModelConfig] = {}
        for name, model_config in ai_models_data.items():
            if name == "default":
                continue

            # Get API key from environment variable
            env_key = f"{name.upper()}_API_KEY"
            api_key = os.getenv(env_key, model_config.get("api_key", ""))

            # Update config with environment variable
            model_config_copy = model_config.copy()
            model_config_copy["api_key"] = api_key

            self.ai_models[name] = AIModelConfig(**model_config_copy)

    def get_ai_model_config(self, model_name: str = None) -> AIModelConfig:
        """Get AI model configuration by name"""
        if model_name is None:
            model_name = self.default_ai_model

        if model_name not in self.ai_models:
            raise ValueError(f"AI model '{model_name}' not found in configuration")

        config = self.ai_models[model_name]
        if not config.enabled:
            raise ValueError(f"AI model '{model_name}' is not enabled")

        if not config.api_key:
            raise ValueError(
                f"API key for '{model_name}' is not set. "
                f"Please set it in .env file or config.yaml"
            )

        return config

    def get_available_ai_models(self) -> list[str]:
        """Get list of available (enabled) AI models"""
        return [name for name, config in self.ai_models.items() if config.enabled and config.api_key]

    def get_upload_path(self) -> Path:
        """Get upload directory path"""
        path = BASE_DIR / self.storage.upload_dir
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_output_path(self) -> Path:
        """Get output directory path"""
        path = BASE_DIR / self.storage.output_dir
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_model_cache_path(self) -> Path:
        """Get model cache directory path"""
        path = BASE_DIR / self.storage.model_cache_dir
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global config instance
config = Config()
