"""Memory monitoring module."""

import psutil
from rich.progress import BarColumn, Progress, TextColumn
from rich.table import Table
from rich.text import Text


def _fmt_bytes(b):
    for unit in ("B", "K", "M", "G", "T"):
        if b < 1024:
            return f"{b:.1f}{unit}"
        b /= 1024
    return f"{b:.1f}P"


def get_memory_info():
    """Return memory info dict."""
    return {
        "virtual": psutil.virtual_memory()._asdict(),
        "swap": psutil.swap_memory()._asdict() if psutil.swap_memory() else None,
    }


def memory_panel():
    """Return a rich renderable for memory overview."""
    info = get_memory_info()
    virt = info["virtual"]

    total = virt["total"]
    used = virt["used"]
    percent = virt["percent"]
    available = virt["available"]

    progress = Progress(
        TextColumn("[bold]RAM[/]"),
        BarColumn(bar_width=None),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    )
    task = progress.add_task("ram", total=100, completed=percent)

    table = Table.grid(padding=(0, 2))
    table.add_column(style="dim", justify="right")
    table.add_column()
    table.add_row("Total:", _fmt_bytes(total))
    table.add_row("Used:", _fmt_bytes(used))
    table.add_row("Available:", _fmt_bytes(available))

    # Swap
    swap_text = Text("")
    if info["swap"]:
        swp = info["swap"]
        swp_total = swp["total"]
        if swp_total > 0:
            swp_percent = swp["percent"]
            swap_text = Text(f"Swap: {_fmt_bytes(swp['used'])} / {_fmt_bytes(swp_total)} ({swp_percent:.0f}%)")

    return Text.assemble(
        progress, "\n",
        table, "\n",
        swap_text, "\n",
    )
