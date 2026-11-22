"""Prevent automatic system sleep only while a specified experiment worker lives."""
import argparse
import ctypes
import sys
import time
import psutil

parser=argparse.ArgumentParser();parser.add_argument("--pid",type=int,required=True);args=parser.parse_args()
worker=psutil.Process(args.pid)
if "resume_pilots.py" not in " ".join(worker.cmdline()):raise RuntimeError("PID is not the pilot driver")
if sys.platform!="win32":raise RuntimeError("This helper is Windows-specific")
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
kernel.SetThreadExecutionState.argtypes=[ctypes.c_uint32]
kernel.SetThreadExecutionState.restype=ctypes.c_uint32
if not kernel.SetThreadExecutionState(0x80000001):raise ctypes.WinError(ctypes.get_last_error())
try:
    while worker.is_running():time.sleep(30)
finally:
    kernel.SetThreadExecutionState(0x80000000)
