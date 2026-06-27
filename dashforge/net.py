"""Network monitoring module."""

import time
import psutil
from rich.table import Table
from rich.text import Text


def _fmt_bytes(b):
    for unit in ("B", "K", "M", "G", "T"):
        if b < 1024:
            return f"{b:.1f}{unit}/s"
        b /= 1024
    return f"{b:.1f}P/s"


_prev_counters = None
_prev_time = None


def get_net_speed():
    """Return network speed for each interface (delta since last call)."""
    global _prev_counters, _prev_time

    cur = psutil.net_io_counters(pernic=True)
    now = time.time()

    if _prev_counters is None or _prev_time is None:
        _prev_counters = cur
        _prev_time = now
        return {iface: {"rx": 0, "tx": 0} for iface in cur}

    delta = now - _prev_time
    speeds = {}
    for iface in cur:
        if iface in _prev_counters:
            rx_b = cur[iface].bytes_recv - _prev_counters[iface].bytes_recv
            tx_b = cur[iface].bytes_sent - _prev_counters[iface].bytes_sent
            speeds[iface] = {
                "rx": max(0, rx_b / delta),
                "tx": max(0, tx_b / delta),
            }
        else:
            speeds[iface] = {"rx": 0, "tx": 0}

    _prev_counters = cur
    _prev_time = now
    return speeds


def net_speeds():
    """Return a rich renderable for network speeds."""
    speeds = get_net_speed()
    table = Table.grid(padding=(0, 2))
    table.add_column(style="dim")
    table.add_column(style="green")
    table.add_column(style="yellow")

    table.add_row(
        Text("[bold underline]Interface[/]"),
        Text("[bold underline]↓ RX[/]"),
        Text("[bold underline]↑ TX[/]"),
    )

    # Filter loopback
    for iface, data in sorted(speeds.items()):
        if iface == "lo":
            continue
        table.add_row(
            iface,
            _fmt_bytes(data["rx"]),
            _fmt_bytes(data["tx"]),
        )

    # Total
    total_rx = sum(d["rx"] for d in speeds.values())
    total_tx = sum(d["tx"] for d in speeds.values())
    table.add_row(
        Text("[bold]Total[/]"),
        Text(f"[bold]{_fmt_bytes(total_rx)}[/]"),
        Text(f"[bold]{_fmt_bytes(total_tx)}[/]"),
    )

    return table
