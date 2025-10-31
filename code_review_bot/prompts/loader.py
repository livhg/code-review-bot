"""Prompt template loader with validation."""

import os
from pathlib import Path
from typing import Dict, List, Optional
import yaml
from pydantic import ValidationError

from code_review_bot.prompts.models import PromptTemplate, PromptVariable


class PromptLoadError(Exception):
    """Error loading prompt template."""

    pass


class PromptLoader:
    """Loads and manages prompt templates from YAML files."""

    def __init__(self, search_paths: Optional[List[Path]] = None) -> None:
        """Initialize prompt loader.

        Args:
            search_paths: Directories to search for prompt templates.
                         If None, uses default paths (built-in + user).
        """
        self.search_paths = search_paths or self._get_default_search_paths()
        self._cache: Dict[str, PromptTemplate] = {}

    def _get_default_search_paths(self) -> List[Path]:
        """Get default search paths for prompt templates."""
        paths = []

        # Built-in prompts (package directory)
        package_dir = Path(__file__).parent.parent
        builtin_prompts = package_dir / "prompts" / "templates"
        if builtin_prompts.exists():
            paths.append(builtin_prompts)

        # User prompts (home directory)
        home_dir = Path.home()
        user_prompts = home_dir / ".code-review-bot" / "prompts"
        if user_prompts.exists():
            paths.append(user_prompts)

        # Current directory prompts
        current_prompts = Path.cwd() / ".code-review-bot" / "prompts"
        if current_prompts.exists():
            paths.append(current_prompts)

        return paths

    def load_template(self, name: str, version: Optional[str] = None) -> PromptTemplate:
        """Load a prompt template by name.

        Args:
            name: Prompt template name (e.g., "python-security")
            version: Specific version to load (e.g., "1.2.0"). If None, loads latest.

        Returns:
            Loaded prompt template

        Raises:
            PromptLoadError: If template not found or invalid
        """
        cache_key = f"{name}@{version}" if version else name

        # Check cache first
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Search for template file
        template_file = self._find_template_file(name, version)
        if not template_file:
            raise PromptLoadError(
                f"Prompt template '{name}' not found in search paths: "
                f"{[str(p) for p in self.search_paths]}"
            )

        # Load and parse template
        try:
            template = self._load_from_file(template_file)
            self._cache[cache_key] = template
            return template
        except Exception as e:
            raise PromptLoadError(f"Failed to load template from {template_file}: {e}") from e

    def load_from_file(self, file_path: Path) -> PromptTemplate:
        """Load a prompt template from a specific file.

        Args:
            file_path: Path to YAML template file

        Returns:
            Loaded prompt template

        Raises:
            PromptLoadError: If file not found or invalid
        """
        if not file_path.exists():
            raise PromptLoadError(f"Template file not found: {file_path}")

        return self._load_from_file(file_path)

    def _load_from_file(self, file_path: Path) -> PromptTemplate:
        """Internal method to load and parse template file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            if not isinstance(data, dict):
                raise PromptLoadError("Template file must contain a YAML dictionary")

            # Convert variables dict to PromptVariable objects
            if "variables" in data and isinstance(data["variables"], dict):
                variables = {}
                for var_name, var_data in data["variables"].items():
                    if isinstance(var_data, dict):
                        variables[var_name] = PromptVariable(name=var_name, **var_data)
                    else:
                        # Simple format: just default value
                        variables[var_name] = PromptVariable(
                            name=var_name, required=False, default=var_data
                        )
                data["variables"] = variables

            template = PromptTemplate(**data)
            template.validate_variables()
            return template

        except yaml.YAMLError as e:
            raise PromptLoadError(f"Invalid YAML syntax: {e}") from e
        except ValidationError as e:
            raise PromptLoadError(f"Invalid template format: {e}") from e

    def _find_template_file(self, name: str, version: Optional[str] = None) -> Optional[Path]:
        """Find template file in search paths."""
        for search_path in self.search_paths:
            if version:
                # Look for versioned file: name@version.yaml
                versioned_file = search_path / f"{name}@{version}.yaml"
                if versioned_file.exists():
                    return versioned_file

            # Look for standard file: name.yaml
            standard_file = search_path / f"{name}.yaml"
            if standard_file.exists():
                # If version specified, check if it matches
                if version:
                    try:
                        template = self._load_from_file(standard_file)
                        if template.metadata.version == version:
                            return standard_file
                    except Exception:
                        continue
                else:
                    return standard_file

        return None

    def list_templates(self) -> List[Dict[str, str]]:
        """List all available prompt templates.

        Returns:
            List of template metadata dicts with name, version, description
        """
        templates = []
        seen = set()

        for search_path in self.search_paths:
            if not search_path.exists():
                continue

            for yaml_file in search_path.glob("*.yaml"):
                try:
                    template = self._load_from_file(yaml_file)
                    template_id = f"{template.metadata.name}@{template.metadata.version}"

                    if template_id not in seen:
                        templates.append(
                            {
                                "name": template.metadata.name,
                                "version": template.metadata.version,
                                "description": template.metadata.description,
                                "language": template.metadata.language or "",
                                "review_type": template.metadata.review_type or "",
                                "file": str(yaml_file),
                            }
                        )
                        seen.add(template_id)
                except Exception:
                    # Skip invalid templates
                    continue

        return sorted(templates, key=lambda t: (t["name"], t["version"]))

    def clear_cache(self) -> None:
        """Clear the template cache."""
        self._cache.clear()

    def add_search_path(self, path: Path) -> None:
        """Add a new search path for templates.

        Args:
            path: Directory path to add
        """
        if path not in self.search_paths:
            self.search_paths.append(path)
            self.clear_cache()  # Clear cache since search paths changed

