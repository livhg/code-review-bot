"""Hierarchical prompt composition system."""

from typing import List, Optional
from code_review_bot.prompts.models import PromptTemplate, PromptMetadata, PromptSettings
from code_review_bot.prompts.loader import PromptLoader


class PromptComposer:
    """Composes prompts from multiple layers (base → language → framework → review-type)."""

    def __init__(self, loader: PromptLoader) -> None:
        """Initialize composer with a prompt loader.

        Args:
            loader: Prompt loader for loading templates
        """
        self.loader = loader

    def compose(
        self,
        base: Optional[str] = None,
        language: Optional[str] = None,
        framework: Optional[str] = None,
        review_type: Optional[str] = None,
    ) -> PromptTemplate:
        """Compose a prompt from multiple layers.

        Args:
            base: Base prompt name (e.g., "base-code-review")
            language: Language-specific prompt (e.g., "python")
            framework: Framework-specific prompt (e.g., "django")
            review_type: Review type prompt (e.g., "security")

        Returns:
            Composed prompt template

        Raises:
            Exception: If any template fails to load
        """
        layers: List[PromptTemplate] = []

        # Load templates in order
        if base:
            layers.append(self.loader.load_template(base))
        if language:
            layers.append(self.loader.load_template(language))
        if framework:
            layers.append(self.loader.load_template(framework))
        if review_type:
            layers.append(self.loader.load_template(review_type))

        if not layers:
            raise ValueError("At least one prompt layer must be specified")

        # Compose from bottom up
        result = layers[0]
        for layer in layers[1:]:
            result = self._merge_templates(result, layer)

        return result

    def compose_from_template(self, template: PromptTemplate) -> PromptTemplate:
        """Compose a prompt by following its 'extends' chain.

        Args:
            template: Template that may extend other templates

        Returns:
            Fully composed template
        """
        if not template.metadata.extends:
            return template

        # Load base template
        base = self.loader.load_template(template.metadata.extends)

        # Recursively compose base
        composed_base = self.compose_from_template(base)

        # Merge with current template
        return self._merge_templates(composed_base, template)

    def _merge_templates(self, base: PromptTemplate, overlay: PromptTemplate) -> PromptTemplate:
        """Merge two templates, with overlay taking precedence.

        Args:
            base: Base template
            overlay: Overlay template (takes precedence)

        Returns:
            Merged template
        """
        # Merge system prompts (concatenate with separator)
        merged_system = base.system_prompt
        if overlay.system_prompt and overlay.system_prompt != base.system_prompt:
            merged_system = f"{base.system_prompt}\n\n{overlay.system_prompt}"

        # Merge user prompts (concatenate with separator)
        merged_user = base.user_prompt_template
        if overlay.user_prompt_template and overlay.user_prompt_template != base.user_prompt_template:
            merged_user = f"{base.user_prompt_template}\n\n{overlay.user_prompt_template}"

        # Merge variables (overlay takes precedence)
        merged_variables = {**base.variables, **overlay.variables}

        # Merge metadata (overlay takes precedence for non-None values)
        merged_metadata = PromptMetadata(
            name=overlay.metadata.name or base.metadata.name,
            version=overlay.metadata.version or base.metadata.version,
            description=overlay.metadata.description or base.metadata.description,
            language=overlay.metadata.language or base.metadata.language,
            framework=overlay.metadata.framework or base.metadata.framework,
            review_type=overlay.metadata.review_type or base.metadata.review_type,
            author=overlay.metadata.author or base.metadata.author,
            tags=list(set(base.metadata.tags + overlay.metadata.tags)),
            extends=None,  # Clear extends in merged result
        )

        # Merge settings (overlay takes precedence for non-None values)
        merged_settings = PromptSettings(
            max_tokens=overlay.settings.max_tokens or base.settings.max_tokens,
            temperature=overlay.settings.temperature
            if overlay.settings.temperature != 0.3
            else base.settings.temperature,
            tone=overlay.settings.tone if overlay.settings.tone != "professional" else base.settings.tone,
            min_system_version=overlay.settings.min_system_version
            or base.settings.min_system_version,
        )

        # Create merged template
        merged = PromptTemplate(
            version=overlay.version,
            metadata=merged_metadata,
            system_prompt=merged_system,
            user_prompt_template=merged_user,
            variables=merged_variables,
            settings=merged_settings,
        )

        return merged

    def auto_compose(
        self,
        language: Optional[str] = None,
        framework: Optional[str] = None,
        review_type: Optional[str] = None,
    ) -> PromptTemplate:
        """Automatically compose a prompt with smart defaults.

        Args:
            language: Programming language
            framework: Framework name
            review_type: Review focus type

        Returns:
            Composed prompt template
        """
        # Start with base
        base = "base-code-review"

        # Try to load language-specific prompt
        lang_prompt = None
        if language:
            try:
                lang_prompt = f"{language.lower()}-base"
                self.loader.load_template(lang_prompt)
            except Exception:
                lang_prompt = None

        # Try to load framework-specific prompt
        framework_prompt = None
        if framework and language:
            try:
                framework_prompt = f"{language.lower()}-{framework.lower()}"
                self.loader.load_template(framework_prompt)
            except Exception:
                framework_prompt = None

        # Try to load review-type prompt
        review_prompt = None
        if review_type:
            try:
                review_prompt = f"{review_type.lower()}-review"
                self.loader.load_template(review_prompt)
            except Exception:
                review_prompt = None

        return self.compose(
            base=base, language=lang_prompt, framework=framework_prompt, review_type=review_prompt
        )

