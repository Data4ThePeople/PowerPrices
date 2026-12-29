"""Get the newest months and rebuild the map, in one command.

    python3 scripts/update.py
"""
import subprocess
import sys
from pathlib import Path

for step in ("fetch_data.py", "build_chart.py"):
    subprocess.run([sys.executable, str(Path(__file__).with_name(step))], check=True)
