"""Configuration loader with file and environment support."""

import os
from pathlib import Path
from typing import Optional
import yaml
from pydantic import ValidationError

from code_review_bot.config.models import Config


class ConfigLoadError(Exception):
    """Error loading configuration."""

    pass


class ConfigLoader:
    """Loads configuration from files and environment variables."""

    DEFAULT_CONFIG_LOCATIONS = [
        Path.home() / ".code-review-bot" / "config.yaml",
        Path.home() / ".code-review-bot.yaml",
        Path.cwd() / ".code-review-bot.yaml",
        Path.cwd() / ".code-review-bot" / "config.yaml",
    ]

    @classmethod
    def load(cls, config_file: Optional[Path] = None) -> Config:
        """Load configuration from file and environment.

        Args:
            config_file: Specific config file to load. If None, searches default locations.

        Returns:
            Loaded configuration

        Raises:
            ConfigLoadError: If configuration is invalid
        """
        config_data = {}

        # Load from file if specified or found
        if config_file:
            config_data = cls._load_from_file(config_file)
        else:
            # Search default locations
            for location in cls.DEFAULT_CONFIG_LOCATIONS:
                if location.exists():
                    config_data = cls._load_from_file(location)
                    break

        # Create config (environment variables will override file values)
        try:
            # Merge file config with environment variables
            if config_data:
                # Create config with file data as defaults
                config = Config(**config_data)
            else:
                # No file found, use defaults and env vars
                config = Config()

            return config

        except ValidationError as e:
            raise ConfigLoadError(f"Invalid configuration: {e}") from e

    @classmethod
    def _load_from_file(cls, file_path: Path) -> dict:
        """Load configuration from YAML file.

        Args:
            file_path: Path to config file

        Returns:
            Configuration dictionary

        Raises:
            ConfigLoadError: If file cannot be loaded
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            if not isinstance(data, dict):
                raise ConfigLoadError(f"Config file must contain a YAML dictionary: {file_path}")

            return data

        except yaml.YAMLError as e:
            raise ConfigLoadError(f"Invalid YAML in config file {file_path}: {e}") from e
        except Exception as e:
            raise ConfigLoadError(f"Failed to load config from {file_path}: {e}") from e

    @classmethod
    def save(cls, config: Config, file_path: Path) -> None:
        """Save configuration to file.

        Args:
            config: Configuration to save
            file_path: Path to save to
        """
        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Convert to dict and save
        config_dict = config.model_dump(exclude_none=True)

        with open(file_path, "w", encoding="utf-8") as f:
            yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)

