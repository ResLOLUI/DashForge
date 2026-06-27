"""GPU monitoring module — uses nvidia-smi if available."""

import subprocess
import shutil
from rich.table import Table
from rich.text import Text


def gpu_available():
    """Check if nvidia-smi is available."""
    return shutil.which("nvidia-smi") is not None


def get_gpu_info():
    """Query nvidia-smi for GPU stats. Returns list of dicts."""
    if not gpu_available():
        return []

    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=index,name,temperature.gpu,utilization.gpu,memory.used,memory.total",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode != 0:
            return []

        gpus = []
        for line in result.stdout.strip().splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 6:
                gpus.append({
                    "index": parts[0],
                    "name": parts[1],
                    "temp": parts[2],
                    "util": parts[3],
                    "mem_used": parts[4],
                    "mem_total": parts[5],
                })
        return gpus
    except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
        return []


def gpu_panel():
    """Return a rich renderable for GPU info."""
    gpus = get_gpu_info()
    if not gpus:
        return Text("[dim]No NVIDIA GPU detected or nvidia-smi not found[/]")

    table = Table(title="[bold]GPU[/]", title_style="bold")
    table.add_column("GPU", style="cyan")
    table.add_column("Name", style="dim")
    table.add_column("Temp", justify="right")
    table.add_column("Util%", justify="right")
    table.add_column("Mem", justify="right")

    for g in gpus:
        temp_color = "green" if int(g["temp"]) < 70 else "yellow" if int(g["temp"]) < 85 else "red"
        util_color = "green" if int(g["util"]) < 50 else "yellow" if int(g["util"]) < 80 else "red"
        table.add_row(
            g["index"],
            g["name"][:30],
            Text(f"{g['temp']}°C", style=temp_color),
            Text(f"{g['util']}%", style=util_color),
            f"{g['mem_used']}/{g['mem_total']} MiB",
        )
    return table
