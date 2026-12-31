"""Bounded, sequential Windows benchmark runner with process-tree ownership."""

import ctypes
import json
import os
import shutil
import socket
import subprocess
import time
from ctypes import wintypes
from pathlib import Path


class IoCounters(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint64) for name in
                ("reads", "writes", "other", "read_bytes", "write_bytes", "other_bytes")]


class BasicLimits(ctypes.Structure):
    _fields_ = [
        ("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64),
        ("flags", wintypes.DWORD), ("working_set_min", ctypes.c_size_t),
        ("working_set_max", ctypes.c_size_t), ("process_limit", wintypes.DWORD),
        ("affinity", ctypes.c_size_t), ("priority", wintypes.DWORD),
        ("scheduling", wintypes.DWORD),
    ]


class ExtendedLimits(ctypes.Structure):
    _fields_ = [("basic", BasicLimits), ("io", IoCounters)] + [
        (name, ctypes.c_size_t) for name in
        ("process_memory", "job_memory", "peak_process_memory", "peak_job_memory")
    ]


class OwnedProcess:
    """Kill only the Windows job created for this child, including descendants."""

    def __init__(self, command, **options):
        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        signatures = {
            "CreateJobObjectW": ([ctypes.c_void_p, wintypes.LPCWSTR], wintypes.HANDLE),
            "SetInformationJobObject": (
                [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD], wintypes.BOOL),
            "AssignProcessToJobObject": ([wintypes.HANDLE, wintypes.HANDLE], wintypes.BOOL),
            "CloseHandle": ([wintypes.HANDLE], wintypes.BOOL),
        }
        for name, (arguments, result) in signatures.items():
            function = getattr(self.kernel, name)
            function.argtypes = arguments
            function.restype = result
        self.handle = self.kernel.CreateJobObjectW(None, None)
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())
        self.process = None
        try:
            limits = ExtendedLimits()
            limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if not self.kernel.SetInformationJobObject(
                self.handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            self.process = subprocess.Popen(
                command, creationflags=subprocess.CREATE_NO_WINDOW, **options
            )
            if not self.kernel.AssignProcessToJobObject(self.handle, int(self.process._handle)):
                error = ctypes.WinError(ctypes.get_last_error())
                self.process.kill()
                raise error
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self.process

    def __exit__(self, *_):
        self.close()

    def close(self):
        if self.handle:
            if not self.kernel.CloseHandle(self.handle):
                raise ctypes.WinError(ctypes.get_last_error())
            self.handle = None
        if self.process:
            self.process.wait(timeout=10)
            for stream in (self.process.stdin, self.process.stdout, self.process.stderr):
                if stream:
                    stream.close()


def capture(command, timeout, *, payload=None, **options):
    with OwnedProcess(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **options
    ) as process:
        try:
            stdout, stderr = process.communicate(payload, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "exit": None, "stdout": b"", "stderr": b""}
        return {
            "status": "ok" if process.returncode == 0 else "exit",
            "exit": process.returncode, "stdout": stdout, "stderr": stderr,
        }


def gibibytes(path):
    return round(shutil.disk_usage(path).free / 2**30, 3)


def snapshot(sample, disks):
    gpu, ram, commit = sample()
    return {
        "gpu_free_gib": round(gpu, 3), "ram_free_gib": round(ram, 3),
        "commit_free_gib": round(commit, 3), "disk_free_gib": [gibibytes(p) for p in disks],
    }


def enforce(resources, *, loading):
    floors = (20, 16, 29) if loading else (1.25, 1.25, 3)
    keys = ("gpu_free_gib", "ram_free_gib", "commit_free_gib")
    low = [key for key, floor in zip(keys, floors) if resources[key] < floor]
    if min(resources["disk_free_gib"]) < 3:
        low.append("disk_free_gib")
    if low:
        raise RuntimeError("resource_guard: " + ", ".join(low))


def available_port(port=0):
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        probe.bind(("127.0.0.1", port))
        return probe.getsockname()[1]


def tree_bytes(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def atomic_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def run_queue(jobs, execute, record, *, limit, deadline, retry_statuses=()):
    """Checkpoint each completed attempt. Each retry gets an independent job workspace."""
    jobs = list(jobs)
    if len(jobs) > limit or len(jobs) != len(set(jobs)):
        raise ValueError("Queue exceeds limit or repeats a job")
    for job in jobs:
        for attempt in (1, 2):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return "deadline"
            result = execute(job, attempt, remaining)
            record(result)
            if result["status"] not in retry_statuses or attempt == 2:
                break
    return "complete"
