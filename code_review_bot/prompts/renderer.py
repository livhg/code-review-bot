"""Prompt renderer with variable interpolation."""

import re
from typing import Any, Dict
from code_review_bot.prompts.models import PromptTemplate, PromptVariableType


class PromptRenderError(Exception):
    """Error rendering prompt template."""

    pass


class PromptRenderer:
    """Renders prompt templates with variable interpolation."""

    def __init__(self, template: PromptTemplate) -> None:
        """Initialize renderer with a template.

        Args:
            template: Prompt template to render
        """
        self.template = template

    def render(self, variables: Dict[str, Any]) -> tuple[str, str]:
        """Render the prompt template with provided variables.

        Args:
            variables: Dictionary of variable values

        Returns:
            Tuple of (system_prompt, user_prompt)

        Raises:
            PromptRenderError: If required variables missing or validation fails
        """
        # Validate and prepare variables
        validated_vars = self._validate_and_prepare_variables(variables)

        # Render system prompt (no variables)
        system_prompt = self.template.system_prompt

        # Render user prompt with variable interpolation
        user_prompt = self._interpolate(self.template.user_prompt_template, validated_vars)

        return system_prompt, user_prompt

    def _validate_and_prepare_variables(self, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Validate variables and apply defaults.

        Args:
            variables: User-provided variables

        Returns:
            Complete variable dict with defaults applied

        Raises:
            PromptRenderError: If validation fails
        """
        result: Dict[str, Any] = {}

        # Check all defined variables
        for var_name, var_def in self.template.variables.items():
            if var_name in variables:
                # Validate type
                value = variables[var_name]
                self._validate_variable_type(var_name, value, var_def.type)
                result[var_name] = value
            elif var_def.required:
                raise PromptRenderError(
                    f"Required variable '{var_name}' not provided. "
                    f"Description: {var_def.description}"
                )
            elif var_def.default is not None:
                result[var_name] = var_def.default
            else:
                result[var_name] = ""

        # Check for undefined variables in template
        template_vars = self.template.get_variable_names()
        for var_name in template_vars:
            if var_name not in self.template.variables:
                # Allow undefined variables if provided
                if var_name in variables:
                    result[var_name] = variables[var_name]
                else:
                    raise PromptRenderError(
                        f"Variable '{var_name}' used in template but not defined in variables"
                    )

        return result

    def _validate_variable_type(
        self, name: str, value: Any, expected_type: PromptVariableType
    ) -> None:
        """Validate that a variable value matches expected type.

        Args:
            name: Variable name
            value: Variable value
            expected_type: Expected type

        Raises:
            PromptRenderError: If type doesn't match
        """
        type_checks = {
            PromptVariableType.STRING: lambda v: isinstance(v, str),
            PromptVariableType.INTEGER: lambda v: isinstance(v, int) and not isinstance(v, bool),
            PromptVariableType.FLOAT: lambda v: isinstance(v, (int, float))
            and not isinstance(v, bool),
            PromptVariableType.BOOLEAN: lambda v: isinstance(v, bool),
            PromptVariableType.LIST: lambda v: isinstance(v, list),
            PromptVariableType.DICT: lambda v: isinstance(v, dict),
        }

        check = type_checks.get(expected_type)
        if check and not check(value):
            raise PromptRenderError(
                f"Variable '{name}' has wrong type. Expected {expected_type.value}, "
                f"got {type(value).__name__}"
            )

    def _interpolate(self, template: str, variables: Dict[str, Any]) -> str:
        """Interpolate variables into template string.

        Args:
            template: Template string with {variable} placeholders
            variables: Variable values

        Returns:
            Interpolated string

        Raises:
            PromptRenderError: If interpolation fails
        """
        try:
            # Use regex to find and replace variables
            def replace_var(match: re.Match[str]) -> str:
                var_name = match.group(1)
                if var_name not in variables:
                    raise PromptRenderError(f"Variable '{var_name}' not found")
                value = variables[var_name]
                # Convert to string
                if isinstance(value, (list, dict)):
                    import json

                    return json.dumps(value, indent=2)
                return str(value)

            pattern = r"\{(\w+)\}"
            result = re.sub(pattern, replace_var, template)
            return result

        except Exception as e:
            if isinstance(e, PromptRenderError):
                raise
            raise PromptRenderError(f"Failed to interpolate template: {e}") from e

    def preview(self, variables: Dict[str, Any]) -> str:
        """Preview the complete rendered prompt.

        Args:
            variables: Variable values

        Returns:
            Complete prompt preview with system and user prompts
        """
        system_prompt, user_prompt = self.render(variables)
        return f"=== SYSTEM PROMPT ===\n{system_prompt}\n\n=== USER PROMPT ===\n{user_prompt}"

    def get_required_variables(self) -> Dict[str, str]:
        """Get list of required variables with descriptions.

        Returns:
            Dict mapping variable names to descriptions
        """
        return {
            name: var.description
            for name, var in self.template.variables.items()
            if var.required
        }

    def get_optional_variables(self) -> Dict[str, tuple[str, Any]]:
        """Get list of optional variables with descriptions and defaults.

        Returns:
            Dict mapping variable names to (description, default) tuples
        """
        return {
            name: (var.description, var.default)
            for name, var in self.template.variables.items()
            if not var.required
        }

