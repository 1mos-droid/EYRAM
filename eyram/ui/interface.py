import asyncio
import threading
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.prompt import Confirm

class UI:
    def __init__(self):
        self.console = Console()

    def _push_telemetry(self, msg_type: str, payload: str):
        """Helper to fire-and-forget telemetry broadcasts."""
        from eyram.system.nervous import nervous_system
        nervous_system.emit(msg_type, payload)

    def boot_message(self):
        self.console.print("[bold blue]⚡ Booting Sovereign Agent into Physical RAM...[/bold blue]")
        self._push_telemetry("STATUS", "BOOTING NEURAL CORE")

    def ready_message(self):
        self.console.print(Panel.fit(
            "[bold green]✅ Sovereign Agent Online[/bold green]\n"
            "   - Chat normally to use memory.\n"
            "   - Type [bold yellow]'assimilate <task>'[/bold yellow] to forge new tools.\n"
            "   - Type [bold yellow]'swarm <task>'[/bold yellow] to deploy multi-agent workflow.\n"
            "   - Type [bold yellow]'execute <skill_name>'[/bold yellow] to run a tool.\n"
            "   - Type [bold yellow]'system <command>'[/bold yellow] to execute kernel tasks.\n"
            "   - Type [bold yellow]'read <url>'[/bold yellow] to ingest web data.\n"
            "   - Type [bold yellow]'daemon start'[/bold yellow] to initialize background monitoring.",
            title="EYRAM CORE", border_style="blue"
            ))
        self._push_telemetry("STATUS", "AWAITING DIRECTIVE")

    def log(self, message, style="dim"):
        self.console.print(f"[bold white][SYSTEM]:[/bold white] [{style}]{message}[/{style}]")
        # Send to HUD Terminal
        from eyram.system.nervous import nervous_system
        nervous_system.emit("LOG", message)

    def error(self, message):
        self.console.print(f"[bold red]❌ ERROR:[/bold red] {message}")
        from eyram.system.nervous import nervous_system
        nervous_system.emit("LOG", f"ERROR: {message}")

    def eyram_header(self):
        self.console.print("\n[bold cyan][EYRAM]:[/bold cyan] ", end="")
        self._push_telemetry("STATUS", "EYRAM IS THINKING")

    def security_override(self, message):
        self._push_telemetry("STATUS", "SECURITY OVERRIDE PENDING")
        result = Confirm.ask(f"[bold red]⚠️ [SECURITY OVERRIDE]:[/bold red] {message}")
        self._push_telemetry("STATUS", "AWAITING DIRECTIVE")
        return result

    def display_code(self, code, lexer="python"):
        syntax = Syntax(code, lexer, theme="monokai", line_numbers=True)
        self.console.print(syntax)
