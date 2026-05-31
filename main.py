"""
main.py
───────
J.A.R.V.I.S. entry point.

Modes:
  python main.py                  — full voice-activated assistant
  python main.py --text "..."     — single command (no mic, great for testing)
  python main.py --serial-test    — hardware serial diagnostics
  python main.py --tts-test       — TTS voice test
  python main.py --check          — validate config / API keys
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

# ── Ensure project root is importable ────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

# ── Rich tracebacks ───────────────────────────────────────────────────────────
from rich.traceback import install as _rich_tb
_rich_tb(show_locals=False, width=100)

from utils.logger import get_logger, console
log = get_logger("main")


# ─────────────────────────────────────────────────────────
# Config validation
# ─────────────────────────────────────────────────────────

def validate_config(verbose: bool = False) -> bool:
    """
    Check all required configuration values are present.
    Returns True if the assistant can start, False otherwise.
    """
    from config.settings import settings
    from rich.table import Table

    ok = True

    if verbose:
        tbl = Table(title="J.A.R.V.I.S. Configuration", border_style="cyan")
        tbl.add_column("Setting", style="bold")
        tbl.add_column("Status")
        tbl.add_column("Value / Note")

    def row(label: str, status: bool, note: str = "") -> None:
        if verbose:
            icon  = "[green]✓[/green]" if status else "[red]✗[/red]"
            style = "green" if status else "red"
            tbl.add_row(label, icon, f"[{style}]{note}[/{style}]")

    # Required
    if settings.llm.api_key:
        row("ANTHROPIC_API_KEY", True, "Set")
    else:
        row("ANTHROPIC_API_KEY", False, "NOT SET — required!")
        ok = False

    # Recommended
    row("ElevenLabs", settings.elevenlabs.enabled,
        f"Voice {settings.elevenlabs.voice_id[:10]}…" if settings.elevenlabs.enabled else "Not configured (will use edge-tts)")
    row("OpenWeather", settings.weather.enabled,
        f"City: {settings.weather.default_city}" if settings.weather.enabled else "Not configured (weather commands disabled)")
    row("STT Engine", True, settings.stt.engine)
    row("Whisper Model", True, settings.stt.whisper_model if settings.stt.engine == "whisper" else "N/A")
    row("TTS Voice", True, settings.edge_tts.voice)
    row("Wake Word", True, f"'{settings.wake_word.keyword}'")
    row("Serial", settings.serial.enabled,
        f"{settings.serial.port} @ {settings.serial.baud}" if settings.serial.enabled else "Disabled")
    row("User Title", True, settings.system.user_title)
    row("Platform", True, settings.platform)

    if verbose:
        console.print(tbl)

    return ok


# ─────────────────────────────────────────────────────────
# Run modes
# ─────────────────────────────────────────────────────────

async def run_assistant() -> None:
    """Full voice pipeline."""
    from core.assistant import Assistant
    assistant = Assistant()
    await assistant.run()


async def run_text_command(text: str) -> None:
    """
    Process a single text command without any microphone.
    Useful for testing, CI, or scripted queries.
    """
    from brain.llm import Brain
    from tts.synthesizer import Synthesizer
    from actions.dispatcher import ActionDispatcher
    from utils.event_bus import Events, bus

    synth      = Synthesizer()
    dispatcher = ActionDispatcher()
    brain      = Brain()

    synth.register()
    dispatcher.register()
    brain.register()

    console.print(f"[user]Command:[/user] {text}")
    await bus.emit(Events.COMMAND_RECEIVED, {"text": text})

    # Allow async chain to complete
    await asyncio.sleep(3.0)


async def run_serial_test() -> None:
    """Print available ports and send a PING to configured port."""
    from hardware.serial_interface import SerialInterface
    from config.settings import settings

    console.rule("[bold cyan]Serial Diagnostics[/bold cyan]")
    si = SerialInterface()
    ports = await si.list_ports()
    console.print(f"[system]Available ports:[/system] {ports}")

    if si.is_connected:
        console.print(
            f"[green]✓ Connected to {settings.serial.port}[/green]. "
            "Sending PING…"
        )
        result = await si.send_command("PING", wait_for_response=True)
        console.print(f"[hardware]Result:[/hardware] {result}")
    else:
        console.print(
            "[yellow]No serial device connected "
            "(or SERIAL_ENABLED=false in .env).[/yellow]"
        )


async def run_tts_test() -> None:
    """Speak a test phrase to verify TTS is working."""
    from tts.synthesizer import Synthesizer
    from config.settings import settings

    synth = Synthesizer()
    console.rule("[bold cyan]TTS Test[/bold cyan]")
    test_phrase = (
        f"Good day, {settings.system.user_title}. "
        f"Voice synthesis is fully operational. "
        f"This is J.A.R.V.I.S., confirming audio output on the "
        f"{synth._tier} engine. All systems are nominal."
    )
    console.print(f"[dim]Speaking:[/dim] {test_phrase}")
    await synth.speak(test_phrase)
    console.print("[green]✓ TTS test complete.[/green]")


# ─────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="jarvis",
        description="J.A.R.V.I.S. — Voice-activated AI assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py                         # Full assistant\n"
            "  python main.py --text 'system status'  # Single command\n"
            "  python main.py --tts-test              # Test voice output\n"
            "  python main.py --serial-test           # Test hardware port\n"
            "  python main.py --check                 # Validate config\n"
        ),
    )
    parser.add_argument(
        "--text", metavar="CMD",
        help="Run a single text command and exit (no microphone).",
    )
    parser.add_argument(
        "--serial-test", action="store_true",
        help="Run serial hardware diagnostics.",
    )
    parser.add_argument(
        "--tts-test", action="store_true",
        help="Play a TTS test phrase.",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="Validate configuration and API keys, then exit.",
    )
    args = parser.parse_args()

    # Always validate before doing anything
    if not validate_config(verbose=(args.check or True)):
        if args.check:
            sys.exit(0)
        if not __import__("config.settings", fromlist=["settings"]).settings.llm.api_key:
            console.print(
                "\n[bold red]Cannot start: ANTHROPIC_API_KEY is not set.[/bold red]\n"
                "  1. Copy [cyan].env.example[/cyan] → [cyan].env[/cyan]\n"
                "  2. Fill in your API keys\n"
                "  3. Run again\n"
            )
            sys.exit(1)

    if args.check:
        console.print("\n[green]Configuration check complete.[/green]")
        sys.exit(0)

    # ── Run selected mode ─────────────────────────────────────
    try:
        if args.serial_test:
            asyncio.run(run_serial_test())
        elif args.tts_test:
            asyncio.run(run_tts_test())
        elif args.text:
            asyncio.run(run_text_command(args.text))
        else:
            asyncio.run(run_assistant())
    except KeyboardInterrupt:
        console.print("\n[dim]J.A.R.V.I.S. offline. Goodbye, Sir.[/dim]")
    except Exception as exc:
        log.exception(f"Fatal error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
