
import sys
import time
import os
from unittest.mock import MagicMock

# Simulation des composants MicroPython
sys.modules["machine"] = MagicMock()
sys.modules["dht"] = MagicMock()

# Compatibilité avec Windows
if not hasattr(time, "sleep_ms"):
    time.sleep_ms = lambda ms: time.sleep(ms / 1000)

if not hasattr(time, "sleep_us"):
    time.sleep_us = lambda us: time.sleep(us / 1000000)

if not hasattr(time, "ticks_ms"):
    time.ticks_ms = lambda: int(time.monotonic() * 1000)

if not hasattr(time, "ticks_diff"):
    time.ticks_diff = lambda nouvelle, ancienne: nouvelle - ancienne

# Le code documenté cible un ESP32.
os.uname = lambda: ("esp32",)

