"""CPU monitoring module."""

import psutil
from rich.progress import BarColumn, Progress, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text


def get_cpu_info():
    """Return CPU usage info as a dict."""
    return {
        "percent": psutil.cpu_percent(interval=0.1),
        "count": psutil.cpu_count(),
        "freq_current": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
        "per_cpu": psutil.cpu_percent(interval=0.1, percpu=True),
        "load_avg": psutil.getloadavg(),
        "times": psutil.cpu_times()._asdict() if psutil.cpu_times() else None,
    }


def cpu_bar():
    """Return a rich renderable for CPU overview."""
    info = get_cpu_info()
    percent = info["percent"]

    progress = Progress(
        TextColumn("[bold]CPU[/]"),
        BarColumn(bar_width=None),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    )
    task = progress.add_task("cpu", total=100, completed=percent)

    # Per-core table
    table = Table.grid(padding=(0, 2))
    table.add_column(justify="right")
    table.add_column()
    for i, p in enumerate(info["per_cpu"]):
        color = "green" if p < 50 else "yellow" if p < 80 else "red"
        table.add_row(f"Core {i}:", Text(f"{p:.0f}%", style=f"bold {color}"))

    load = info["load_avg"]
    load_str = f"Load: {load[0]:.2f} {load[1]:.2f} {load[2]:.2f}"

    freq = info["freq_current"]
    freq_str = f"Freq: {freq['current']/1000:.1f} GHz" if freq else "Freq: N/A"

    return Text.assemble(
        progress, "\n",
        load_str, "\n",
        freq_str, "\n\n",
        Text("[bold underline]Per-Core[/]"), "\n",
        table, "\n",
    )
