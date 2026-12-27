"""
run_all.py
Runs the full pipeline in order.
"""
import subprocess
import sys

scripts = [
    "build_integrated_dataset.py",
    "explore_integrated.py",
    "model_mixed_effects.py",
    "visualize_results.py",
]

for s in scripts:
    print(f"\n{'='*70}")
    print(f"Running {s}")
    print('='*70)
    result = subprocess.run([sys.executable, s])
    if result.returncode != 0:
        print(f"ERROR: {s} failed with code {result.returncode}")
        sys.exit(1)

print("\nAll scripts completed successfully.")