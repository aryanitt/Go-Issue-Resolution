import argparse
import sys
import os
import time

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
    from rich.live import Live
    from rich.table import Table
    from rich.text import Text
except ImportError:
    # Fallback to standard print if rich is not installed
    class Text:
        @staticmethod
        def styled(text, style=None): return text
    class Console:
        def print(self, *args, **kwargs):
            text = " ".join(str(x) for x in args)
            print(text)
    class Panel:
        @classmethod
        def fit(cls, text, title=None, border_style=None): return text
    Markdown = lambda x: x
    Live = lambda x, **k: None

from core.orchestrator import IssueSolverOrchestrator

def main():
    parser = argparse.ArgumentParser(description="Go Issue Resolution Framework CLI")
    parser.add_argument("--repo-path", required=True, help="Path to local Go repository")
    parser.add_argument("--issue-title", required=True, help="Title of the GitHub issue")
    parser.add_argument("--issue-desc", required=True, help="Description of the GitHub issue")
    parser.add_argument("--provider", default="mock", choices=["mock", "openai", "anthropic", "gemini"], help="Engine Backend Provider")
    parser.add_argument("--model", help="Backend Model (optional)")
    parser.add_argument("--api-key", help="Backend API Key (optional)")
    
    args = parser.parse_args()
    console = Console()

    console.print(Panel.fit(
        "[bold cyan]* GO ISSUE RESOLUTION FRAMEWORK *[/bold cyan]\n"
        "[italic text_secondary]Modular Pipeline Workflow Engine for Go Codebases[/italic text_secondary]",
        border_style="cyan"
    ))
    
    console.print(f"[bold]Target Repository Path:[/bold] {args.repo_path}")
    console.print(f"[bold]Engine Provider:[/bold] {args.provider}")
    console.print(f"[bold]Issue Title:[/bold] {args.issue_title}\n")
    
    # SSE/Terminal log callback
    def cli_callback(agent: str, event_type: str, message: str):
        timestamp = time.strftime("%H:%M:%S")
        if event_type == "status_change":
            console.print(f"[[dim]{timestamp}[/dim]] [bold green]>>> {message}[/bold green]")
        elif event_type == "start":
            console.print(f"[[dim]{timestamp}[/dim]] [bold magenta][{agent}][/bold magenta] {message}")
        elif event_type == "complete":
            console.print(f"[[dim]{timestamp}[/dim]] [bold green][{agent}] [OK] {message}[/bold green]")
        elif event_type == "error":
            console.print(f"[[dim]{timestamp}[/dim]] [bold red][{agent}] [ERROR] {message}[/bold red]")
        elif event_type == "tool_execution":
            console.print(f"  [dim]* {message}[/dim]")
        elif event_type == "tool_response":
            # Truncate response lines for neat console reading
            snippet = message[:120].replace('\n', ' ') + '...' if len(message) > 120 else message
            console.print(f"  [dim]> Response: {snippet}[/dim]")
        else:
            # Thinking / standard chat
            console.print(f"[[dim]{timestamp}[/dim]] [cyan][{agent}][/cyan] Thinking...")

    # Initialize solver
    orchestrator = IssueSolverOrchestrator(
        repo_path=args.repo_path,
        issue_title=args.issue_title,
        issue_desc=args.issue_desc,
        provider=args.provider,
        model=args.model,
        api_key=args.api_key
    )
    orchestrator.register_listener(cli_callback)
    
    # Run
    state = orchestrator.run()
    
    if state["status"] == "completed":
        console.print("\n" + "="*80)
        console.print(Panel("[bold green]Workflow Successfully Completed![/bold green]", border_style="green"))
        
        # Display Final PR Summary
        console.print("\n[bold cyan]=== Generated Pull Request Summary ===[/bold cyan]\n")
        console.print(Markdown(state["pr_output"]))
        
        console.print("\n[bold cyan]=== Code Changes Applied (Diff Summary) ===[/bold cyan]\n")
        console.print(Markdown(state["coder_output"]))
    else:
        console.print("\n" + "="*80)
        console.print(Panel("[bold red]Workflow execution failed.[/bold red]", border_style="red"))

if __name__ == "__main__":
    main()
