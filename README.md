# DashForge

**Real-time terminal monitoring dashboard.** Because `htop` is cool but I wanted something I could actually hack on without reading C.

![screenshot](https://img.shields.io/badge/status-working-brightgreen)
![python](https://img.shields.io/badge/python-3.8%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

---

## What is this?

DashForge is a Python-based terminal dashboard that shows you what your system is doing in real-time. CPU per-core usage, memory, disk, network I/O, GPU stats (if you have NVIDIA), and top processes — all in one terminal window.

```
┌─────────────────────────────────────────────────────────┐
│                     DashForge  2025-06-27 16:07:42       │
├──────────────────────────┬──────────────────────────────┤
│ CPU                      │ Disk                         │
│ ████████████████████ 48% │ Mount     Size  Used  Free   │
│ Core 0: 12%              │ /         29G   18G   11G    │
│ Core 1: 84% 🔥           │ /boot    488M  135M  353M   │
│ Core 2: 31%              │                              │
│ Core 3: 65%              │ Network                      │
│ Load: 2.45 1.32 1.08     │ Interface   ↓ RX       ↑ TX  │
│ Freq: 2.4 GHz            │ eth0      1.2MB/s  340KB/s   │
│                          │ wlan0      42KB/s     8KB/s  │
│ Memory                   │ Total     1.2MB/s  348KB/s   │
│ ████████████████ 62%    │                              │
│ Total: 15.6G             │ Processes                    │
│ Used: 9.7G               │ PID   Name         CPU% MEM% │
│ Available: 5.9G          │ 1823  chrome        24.1 12.3│
│ Swap: 0.0 / 2.0G (0%)   │ 1054  python        12.4  2.1│
│                          │ 2341  Xorg           5.2  3.4│
│ GPU                      │ ...                         │
│ ─────────────────────────│                              │
│ No NVIDIA GPU detected   │                              │
├──────────────────────────┴──────────────────────────────┤
│            Press Ctrl+C to exit | Refreshing every 2s    │
└─────────────────────────────────────────────────────────┘
```

*Yeah I know the GPU section is sad if you don't have one. Deal with it.*

## Demo

[![asciicast](https://asciinema.org/a/placeholder.svg)](https://asciinema.org/a/placeholder)

*Replace placeholder with actual asciinema link when you record one. I'd record one but this VM is headless and I'm lazy.*

## Installation

```bash
# Clone it
git clone https://github.com/ResLOLUI/DashForge.git
cd DashForge

# Install deps
pip install -r requirements.txt
# or just
pip install psutil rich
# or
pip install -e .
```

## Usage

```bash
# If you installed with -e
dashforge

# Or just run directly
python main.py
```

Hit `Ctrl+C` to exit. That's it.

## Requirements

- Python 3.8+
- Linux (uses `/proc`, won't work on Windows unless you're doing WSL)
- `psutil` — system stats
- `rich` — pretty terminal output
- `nvidia-smi` — optional, only if you want GPU stats

## How it works

Every module in `dashforge/` gathers system info using `psutil` and returns Rich renderable objects. The `ui.py` module arranges them in a `Layout`, wraps them in `Panel`s, and updates everything every 2 seconds using Rich's `Live` display.

The refresh interval is hardcoded to 2s because I didn't feel like adding argparse. PRs welcome.

## Problems I ran into building this

### 1. `psutil.cpu_percent(percpu=True)` blocks

First call to `cpu_percent()` with `percpu=True` returns 0.0 for everything because psutil needs a measurement interval to compare. I had to learn this the hard way staring at all-zero cores wondering if my CPU was dead. It's not — you just need to call it twice or use `interval`.

### 2. Rich Layout fights you

Rich's `Layout` is powerful but the error messages are... not. I spent 45 minutes wondering why my layout was a blank screen. Turns out I was updating a layout split that didn't exist because I reused the same `Layout` object. The fix was rebuilding the layout every refresh cycle. Is it efficient? No. Does it work? Yes.

### 3. Network speed without history

Getting network *speed* (not total bytes) requires storing the previous counter and computing delta. On first run, I had to return zeros because there's no previous data. The global variables in `net.py` make me slightly uncomfortable but it works and I'm not overengineering this.

### 4. GPU module error handling

`nvidia-smi` spits out different things depending on the driver version. On one machine I tested, the CSV parsing broke because of a trailing comma in the output. The current code is... forgiving. If it doesn't work, it just shows "No NVIDIA GPU detected" which is technically true for most of my machines.

### 5. Terminal resize

Rich handles terminal resize automatically with `Live`, but the layout reflows in ways that sometimes clip content. On a 80x24 terminal you'll see maybe 2 processes. On a big terminal it's beautiful. Solution: make your terminal bigger.

### 6. The README

I always struggle with READMEs. Either too little info or a 5000-word novel. This is probably too long. Whatever.

## File structure

```
dashforge/
├── dashforge/
│   ├── __init__.py
│   ├── cpu.py        # CPU usage, per-core, load, freq
│   ├── memory.py     # RAM + swap stats
│   ├── disk.py       # Disk partition usage
│   ├── net.py        # Network I/O speed per interface
│   ├── gpu.py        # NVIDIA GPU via nvidia-smi
│   ├── process.py    # Top processes by CPU
│   └── ui.py         # Rich layout & live display
├── main.py           # Entry point
├── setup.py          # pip installable
├── README.md         # This file
└── requirements.txt  # Dependencies
```

## Contributing

Open an issue or send a PR. I'm not picky.

## License

MIT. Do whatever you want.
