"""Main CLI entry point."""

import sys
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.table import Table
from rich.syntax import Syntax

from code_review_bot.prompts.loader import PromptLoader
from code_review_bot.prompts.renderer import PromptRenderer
from code_review_bot.prompts.composer import PromptComposer
from code_review_bot.config.loader import ConfigLoader
from code_review_bot.utils.token_counter import TokenCounter, LLMProvider

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def main() -> None:
    """AI-powered code review with optimized prompts."""
    pass


@main.command()
@click.option("--prompt", "-p", help="Prompt template name")
@click.option("--language", "-l", help="Programming language")
@click.option("--framework", "-f", help="Framework name")
@click.option("--review-type", "-t", multiple=True, help="Review type (can specify multiple)")
@click.option("--config", type=click.Path(exists=True), help="Config file path")
@click.option("--preview", is_flag=True, help="Preview prompt without sending to LLM")
@click.option("--show-tokens", is_flag=True, help="Show token count")
@click.option("--input-file", type=click.Path(exists=True), help="Read diff from file")
@click.option("--output-file", type=click.Path(), help="Write review to file")
def review(
    prompt: Optional[str],
    language: Optional[str],
    framework: Optional[str],
    review_type: tuple[str, ...],
    config: Optional[str],
    preview: bool,
    show_tokens: bool,
    input_file: Optional[str],
    output_file: Optional[str],
) -> None:
    """Review code changes from git diff.

    Reads diff from stdin or file and generates code review using LLM.

    Examples:
        git diff | code-review review
        git diff | code-review review --language python --review-type security
        git show HEAD | code-review review --preview
    """
    try:
        # Load configuration
        config_obj = ConfigLoader.load(Path(config) if config else None)

        # Read diff content
        if input_file:
            with open(input_file, "r") as f:
                diff_content = f.read()
        else:
            if sys.stdin.isatty():
                console.print(
                    "[yellow]No input provided. Please pipe git diff or use --input-file[/yellow]"
                )
                console.print("\nExample: git diff | code-review review")
                sys.exit(1)
            diff_content = sys.stdin.read()

        if not diff_content.strip():
            console.print("[yellow]No diff content provided[/yellow]")
            sys.exit(1)

        # Initialize prompt system
        loader = PromptLoader()
        composer = PromptComposer(loader)

        # Determine which prompt to use
        if prompt:
            template = loader.load_template(prompt)
        elif language or framework or review_type:
            # Auto-compose from components
            template = composer.auto_compose(
                language=language or config_obj.prompt.language,
                framework=framework or config_obj.prompt.framework,
                review_type=review_type[0] if review_type else None,
            )
        else:
            # Use default
            default_prompt = config_obj.prompt.default_prompt or "base-code-review"
            template = loader.load_template(default_prompt)

        # Render prompt
        renderer = PromptRenderer(template)
        system_prompt, user_prompt = renderer.render({"diff_content": diff_content})

        # Show token count if requested
        if show_tokens or preview:
            counter = TokenCounter()
            provider = LLMProvider(config_obj.llm.provider)
            total_text = system_prompt + "\n\n" + user_prompt
            token_count = counter.count_tokens(total_text, provider, config_obj.llm.model)
            context_window = counter.get_context_window(config_obj.llm.model)

            console.print(f"\n[cyan]Token Count:[/cyan] {token_count:,}")
            console.print(f"[cyan]Context Window:[/cyan] {context_window:,}")
            console.print(
                f"[cyan]Usage:[/cyan] {(token_count / context_window * 100):.1f}%"
            )

            if token_count > context_window * 0.8:
                console.print(
                    "[yellow]⚠ Warning: Approaching context window limit[/yellow]"
                )

        # Preview mode - show prompt and exit
        if preview:
            console.print("\n[bold cyan]=== SYSTEM PROMPT ===[/bold cyan]")
            console.print(system_prompt)
            console.print("\n[bold cyan]=== USER PROMPT ===[/bold cyan]")
            console.print(user_prompt[:500] + "..." if len(user_prompt) > 500 else user_prompt)
            return

        # TODO: Actually send to LLM and get review
        # For now, just show that we would send it
        console.print("\n[green]✓[/green] Prompt prepared successfully")
        console.print("[yellow]Note: LLM integration not yet implemented[/yellow]")
        console.print("\nUse --preview to see the full prompt")

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        if config_obj and config_obj.verbose:
            import traceback

            console.print(traceback.format_exc())
        sys.exit(1)


@main.command()
@click.option("--verbose", "-v", is_flag=True, help="Show detailed information")
def list_prompts(verbose: bool) -> None:
    """List all available prompt templates."""
    try:
        loader = PromptLoader()
        templates = loader.list_templates()

        if not templates:
            console.print("[yellow]No prompt templates found[/yellow]")
            return

        table = Table(title="Available Prompt Templates", show_header=True)
        table.add_column("Name", style="cyan")
        table.add_column("Version", style="green")
        table.add_column("Language", style="yellow")
        table.add_column("Review Type", style="magenta")
        table.add_column("Description", style="white")

        if verbose:
            table.add_column("File", style="dim")

        for template in templates:
            row = [
                template["name"],
                template["version"],
                template["language"] or "-",
                template["review_type"] or "-",
                template["description"][:50] + "..." if len(template["description"]) > 50 else template["description"],
            ]
            if verbose:
                row.append(template["file"])
            table.add_row(*row)

        console.print(table)
        console.print(f"\n[dim]Total: {len(templates)} templates[/dim]")

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@main.command()
@click.argument("prompt_name")
@click.option("--version", "-v", help="Specific version to show")
def show_prompt(prompt_name: str, version: Optional[str]) -> None:
    """Show details of a specific prompt template."""
    try:
        loader = PromptLoader()
        template = loader.load_template(prompt_name, version)

        console.print(f"\n[bold cyan]Prompt:[/bold cyan] {template.metadata.name}")
        console.print(f"[bold cyan]Version:[/bold cyan] {template.metadata.version}")
        console.print(f"[bold cyan]Description:[/bold cyan] {template.metadata.description}")

        if template.metadata.language:
            console.print(f"[bold cyan]Language:[/bold cyan] {template.metadata.language}")
        if template.metadata.framework:
            console.print(f"[bold cyan]Framework:[/bold cyan] {template.metadata.framework}")
        if template.metadata.review_type:
            console.print(f"[bold cyan]Review Type:[/bold cyan] {template.metadata.review_type}")
        if template.metadata.extends:
            console.print(f"[bold cyan]Extends:[/bold cyan] {template.metadata.extends}")

        console.print(f"\n[bold cyan]System Prompt:[/bold cyan]")
        console.print(template.system_prompt[:300] + "..." if len(template.system_prompt) > 300 else template.system_prompt)

        console.print(f"\n[bold cyan]Variables:[/bold cyan]")
        for var_name, var_def in template.variables.items():
            req = "[red]required[/red]" if var_def.required else "[green]optional[/green]"
            console.print(f"  • {var_name} ({var_def.type.value}, {req}): {var_def.description}")

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@main.command()
@click.argument("prompt_name")
@click.option("--diff-file", type=click.Path(exists=True), help="Sample diff file")
def validate_prompt(prompt_name: str, diff_file: Optional[str]) -> None:
    """Validate a prompt template."""
    try:
        loader = PromptLoader()
        template = loader.load_template(prompt_name)

        console.print(f"[green]✓[/green] Template loaded successfully: {template.metadata.name}")
        console.print(f"[green]✓[/green] Version: {template.metadata.version}")
        console.print(f"[green]✓[/green] Variables defined: {len(template.variables)}")

        # Try rendering with sample data
        if diff_file:
            with open(diff_file, "r") as f:
                diff_content = f.read()

            renderer = PromptRenderer(template)
            system_prompt, user_prompt = renderer.render({"diff_content": diff_content})

            console.print(f"[green]✓[/green] Rendered successfully")
            console.print(f"  System prompt: {len(system_prompt)} chars")
            console.print(f"  User prompt: {len(user_prompt)} chars")

        console.print("\n[bold green]✓ Prompt is valid[/bold green]")

    except Exception as e:
        console.print(f"[red]✗ Validation failed:[/red] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
