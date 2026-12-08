"""Shared helpers: compile/cache the Swift Vision helper."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "vtrack.swift")
BIN = os.path.join(HERE, "bin", "vtrack")


def ensure_binary():
    os.makedirs(os.path.dirname(BIN), exist_ok=True)
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SRC):
        r = subprocess.run(["swiftc", "-O", "-swift-version", "5", "-suppress-warnings", SRC, "-o", BIN],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.stderr.write(r.stderr)
            raise SystemExit("swiftc failed")
    return BIN
