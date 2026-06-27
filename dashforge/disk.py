"""Disk monitoring module."""

import psutil
from rich.progress import BarColumn, Progress, TextColumn
from rich.table import Table


def _fmt_bytes(b):
    for unit in ("B", "K", "M", "G", "T"):
        if b < 1024:
            return f"{b:.1f}{unit}"
        b /= 1024
    return f"{b:.1f}P"


def get_disk_info():
    """Return disk partitions info."""
    partitions = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append({
                "device": part.device,
                "mount": part.mountpoint,
                "fstype": part.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent,
            })
        except PermissionError:
            pass
    return partitions


def disk_table():
    """Return a rich table for disk usage."""
    disks = get_disk_info()
    table = Table(title="[bold]Disk Usage[/]", title_style="bold")
    table.add_column("Mount", style="cyan")
    table.add_column("Device", style="dim")
    table.add_column("Size", justify="right")
    table.add_column("Used", justify="right")
    table.add_column("Free", justify="right")
    table.add_column("Use%", justify="right")

    for d in disks:
        color = "green" if d["percent"] < 70 else "yellow" if d["percent"] < 90 else "red"
        table.add_row(
            d["mount"],
            d["device"],
            _fmt_bytes(d["total"]),
            _fmt_bytes(d["used"]),
            _fmt_bytes(d["free"]),
            f"[{color}]{d['percent']:.0f}%[/]",
        )
    return table
