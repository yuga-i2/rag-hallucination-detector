"""Run first (needs only Python; psutil and torch give more detail)."""
import platform
import shutil
import subprocess
import sys

print("OS:", platform.platform())
print("Python:", sys.version.split()[0])
try:
    import psutil
    print(f"RAM: {psutil.virtual_memory().total / 1e9:.1f} GB")
except ImportError:
    print("RAM: run 'pip install psutil' and retry")
print(f"Free disk: {shutil.disk_usage('.').free / 1e9:.1f} GB")

vram = 0.0
if shutil.which("nvidia-smi"):
    out = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
        capture_output=True, text=True).stdout.strip()
    if out:
        name, mb = out.splitlines()[0].rsplit(",", 1)
        vram = float(mb) / 1024
        print(f"GPU: {name} ({vram:.1f} GB)")
if vram >= 3.5:
    print("Advice: train locally. If out of memory, add --batch 8.")
else:
    print("Advice: use --quick locally and notebooks/colab_train.ipynb for full training.")
