"""Terminal UI — built with Rich."""

from datetime import datetime

from rich.align import Align
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.spinner import Spinner
from rich.text import Text
from rich import box

from .cpu import cpu_bar
from .memory import memory_panel
from .disk import disk_table
from .net import net_speeds
from .gpu import gpu_panel
from .process import processes_table


def make_layout() -> Layout:
    """Build the layout for the dashboard."""
    layout = Layout()

    layout.split(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=1),
    )
    layout["body"].split_row(
        Layout(name="left"),
        Layout(name="right"),
    )
    layout["left"].split(
        Layout(name="cpu"),
        Layout(name="memory"),
        Layout(name="gpu"),
    )
    layout["right"].split(
        Layout(name="disk"),
        Layout(name="net"),
        Layout(name="process"),
    )
    return layout


def build_dashboard() -> Layout:
    """Assemble all components into the layout."""
    layout = make_layout()

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header_text = Text.assemble(
        (" DashForge ", "bold white on blue"),
        " ",
        (now, "dim"),
        justify="center",
    )
    layout["header"].update(Panel(header_text, style="blue", box=box.ROUNDED))

    try:
        layout["cpu"].update(Panel(cpu_bar(), title="CPU", border_style="cyan"))
    except Exception as e:
        layout["cpu"].update(Panel(Text(f"[red]Error:[/] {e}"), title="CPU", border_style="red"))

    try:
        layout["memory"].update(Panel(memory_panel(), title="Memory", border_style="green"))
    except Exception as e:
        layout["memory"].update(Panel(Text(f"[red]Error:[/] {e}"), title="Memory", border_style="red"))

    try:
        layout["gpu"].update(Panel(gpu_panel(), title="GPU", border_style="magenta"))
    except Exception as e:
        layout["gpu"].update(Panel(Text(f"[red]Error:[/] {e}"), title="GPU", border_style="red"))

    try:
        layout["disk"].update(Panel(disk_table(), title="Disk", border_style="yellow"))
    except Exception as e:
        layout["disk"].update(Panel(Text(f"[red]Error:[/] {e}"), title="Disk", border_style="red"))

    try:
        layout["net"].update(Panel(net_speeds(), title="Network", border_style="blue"))
    except Exception as e:
        layout["net"].update(Panel(Text(f"[red]Error:[/] {e}"), title="Network", border_style="red"))

    try:
        layout["process"].update(Panel(processes_table(), title="Processes", border_style="white"))
    except Exception as e:
        layout["process"].update(Panel(Text(f"[red]Error:[/] {e}"), title="Processes", border_style="red"))

    footer_text = Text.assemble(
        " [dim]Press[/] ",
        (" Ctrl+C ", "bold white on red"),
        " [dim]to exit | Refreshing every 2s[/]",
        justify="center",
    )
    layout["footer"].update(Panel(footer_text, style="dim", box=box.ROUNDED))

    return layout


def run():
    """Run the live dashboard."""
    try:
        with Live(build_dashboard(), refresh_per_second=0.5, screen=True) as live:
            while True:
                try:
                    live.update(build_dashboard())
                except KeyboardInterrupt:
                    break
    except KeyboardInterrupt:
        pass
    finally:
        print("\n👋 Exited DashForge.")
