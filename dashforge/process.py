"""Process monitoring module."""

import psutil
from rich.table import Table
from rich.text import Text


def _fmt_bytes(b):
    for unit in ("B", "K", "M", "G"):
        if b < 1024:
            return f"{b:.1f}{unit}"
        b /= 1024
    return f"{b:.1f}P"


def get_top_processes(limit=10):
    """Return top N processes by CPU usage."""
    processes = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "memory_info"]):
        try:
            pinfo = proc.info
            processes.append({
                "pid": pinfo["pid"],
                "name": pinfo["name"] or "?",
                "cpu": pinfo["cpu_percent"] or 0.0,
                "mem_percent": pinfo["memory_percent"] or 0.0,
                "mem_rss": pinfo["memory_info"].rss if pinfo["memory_info"] else 0,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    processes.sort(key=lambda p: p["cpu"], reverse=True)
    return processes[:limit]


def processes_table(limit=10):
    """Return a rich table of top processes."""
    procs = get_top_processes(limit)

    if not procs:
        return Text("[dim]No process data available[/]")

    table = Table(title="[bold]Top Processes[/]", title_style="bold")
    table.add_column("PID", style="dim", justify="right")
    table.add_column("Name")
    table.add_column("CPU%", justify="right")
    table.add_column("MEM%", justify="right")
    table.add_column("RSS", justify="right")

    for p in procs:
        cpu_color = "green" if p["cpu"] < 10 else "yellow" if p["cpu"] < 50 else "red"
        table.add_row(
            str(p["pid"]),
            p["name"][:30],
            Text(f"{p['cpu']:.1f}", style=cpu_color),
            f"{p['mem_percent']:.1f}",
            _fmt_bytes(p["mem_rss"]),
        )
    return table
