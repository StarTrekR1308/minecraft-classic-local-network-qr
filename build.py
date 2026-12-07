import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEP = os.pathsep

args = [
    sys.executable,
    "-m",
    "PyInstaller",
    "--noconfirm",
    "--clean",
    "--windowed",
    "--name",
    "McClassic-Local-Network-QR",
    "--collect-all",
    "segno",
    "--add-data",
    f"{ROOT / '127.0.0.1_8081'}{SEP}127.0.0.1_8081",
    "--add-data",
    f"{ROOT / 'f6vFl0Es8foI.net'}{SEP}f6vFl0Es8foI.net",
]

if sys.platform == "darwin":
    args.extend(
        ["--onedir", "--osx-bundle-identifier", "com.mcclassic.localnetworkqr"]
    )
else:
    args.append("--onefile")

args.append(str(ROOT / "app.py"))

if sys.platform == "darwin":
    subprocess.run(["xattr", "-cr", str(ROOT / "127.0.0.1_8081")], check=False)
    subprocess.run(["xattr", "-cr", str(ROOT / "f6vFl0Es8foI.net")], check=False)

subprocess.check_call(args, cwd=ROOT)
