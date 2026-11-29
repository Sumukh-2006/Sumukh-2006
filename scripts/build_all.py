"""Rebuild every asset from data/ (offline). Live refresh is `build_stats.py --online` / `build_orbit.py --online`."""
import subprocess
import sys
from common import ROOT

for script, required in [("build_stats.py", True), ("build_orbit.py", True), ("build_containment.py", True),
                         ("build_fraud.py", True), ("build_results.py", False)]:
    r = subprocess.run([sys.executable, f"scripts/{script}"], cwd=ROOT)
    if r.returncode and required:
        sys.exit(r.returncode)
