"""
Configuration management module.
"""
import os
from pathlib import Path
from typing import Optional
import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class LLMConfig(BaseModel):
    api_base: str = ""
    api_key: str = ""
    model_name: str = ""
    embedding_model: str = ""
    temperature: float = 0.7
    max_tokens: int = 4096


class EmailConfig(BaseModel):
    enabled: bool = False
    client_id: str = ""
    tenant_id: str = ""
    sync_interval: int = 300
    auto_sync: bool = True


class AppConfig(BaseModel):
    data_dir: str = str(Path.home() / ".knowledge_assistant" / "data")
    theme: str = "light"
    language: str = "zh_CN"
    auto_save: bool = True
    auto_save_interval: int = 30


class Settings(BaseSettings):
    app: AppConfig = AppConfig()
    llm: LLMConfig = LLMConfig()
    email: EmailConfig = EmailConfig()
    
    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"


_settings: Optional[Settings] = None
_config_path: Optional[Path] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def get_config_path() -> Path:
    global _config_path
    if _config_path is None:
        config_dir = Path.home() / ".knowledge_assistant"
        config_dir.mkdir(parents=True, exist_ok=True)
        _config_path = config_dir / "config.yaml"
    return _config_path


def save_settings(settings: Settings):
    config_path = get_config_path()
    with open(config_path, 'w', encoding='utf-8') as f:
        yaml.dump(settings.model_dump(), f, allow_unicode=True, default_flow_style=False)


def load_settings() -> Settings:
    global _settings
    config_path = get_config_path()
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}
        _settings = Settings(**data)
    else:
        _settings = Settings()
        save_settings(_settings)
    return _settings


def init_config():
    settings = load_settings()
    Path(settings.app.data_dir).mkdir(parents=True, exist_ok=True)
    for subdir in ['db', 'notes', 'templates', 'web_cache', 'downloads']:
        (Path(settings.app.data_dir) / subdir).mkdir(exist_ok=True)
    return settings
