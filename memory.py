"""Run the same installer shipped in the memory-init skill."""
import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parent / "skills/memory-init/scripts/setup_memory.py"),
                   run_name="__main__")
