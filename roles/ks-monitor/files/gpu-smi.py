# Copyright (c) 2026 PanShu author (gjing1st)
# SPDX-License-Identifier: LicenseRef-PanShu-Community-1.0
# Internal use permitted. Commercial redistribution requires permission. See LICENSING.md.

"""Prometheus endpoint for NVIDIA cards, including GRID guests without DCGM."""
import csv
import io
import math
import os
import platform
import shutil
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

FIELDS = "index,uuid,name,memory.used,memory.total,utilization.gpu,temperature.gpu,power.draw"
METRICS = (
    ("FB_USED_BYTES", 1048576),
    ("FB_CAPACITY_BYTES", 1048576),
    ("GPU_UTIL", 1),
    ("GPU_TEMP", 1),
    ("POWER_USAGE", 1),
)


def command():
    smi = shutil.which("nvidia-smi") or "/usr/bin/nvidia-smi"
    # The offline installer uses musl. NVIDIA's injected binary needs glibc.
    arch = platform.machine()
    loader = {"x86_64": "ld-linux-x86-64.so.2", "aarch64": "ld-linux-aarch64.so.1"}.get(arch)
    paths = ["/host/lib/" + arch + "-linux-gnu", "/host/lib64", "/host/lib"]
    if loader:
        for directory in paths:
            binary = Path(directory, loader)
            if binary.is_file():
                libs = paths + ["/usr/lib64", "/usr/lib", "/usr/lib/" + arch + "-linux-gnu"]
                return [str(binary), "--library-path", ":".join(libs), smi]
    return [smi]


def escape(value):
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def render(output, node):
    lines = []
    for row in csv.reader(io.StringIO(output), skipinitialspace=True):
        if len(row) != 8 or not row[0].isdigit() or not row[1].startswith("GPU-"):
            continue
        labels = 'node="%s",gpu="%s",UUID="%s",modelName="%s"' % tuple(
            escape(v) for v in (node, *row[:3])
        )
        for (key, factor), value in zip(METRICS, row[3:]):
            try:
                number = float(value)
            except ValueError:
                continue  # vGPU drivers may return [N/A] for power or temperature.
            if math.isfinite(number) and number >= 0:
                lines.append("DCGM_FI_DEV_%s{%s} %s\n" % (key, labels, number * factor))
    return "".join(lines).encode()


class Metrics(BaseHTTPRequestHandler):
    timeout = 10

    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return
        try:
            output = subprocess.check_output(
                command() + ["--query-gpu=" + FIELDS, "--format=csv,noheader,nounits"],
                text=True, timeout=8,
            )
            body = render(output, os.environ["NODE_NAME"])
        except (OSError, subprocess.SubprocessError, UnicodeError, csv.Error):
            body = b""
        if not body:
            self.send_error(503, "No GPU samples")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_request(self, code="-", size="-"):
        if code != 200:
            super().log_request(code, size)


if __name__ == "__main__":
    HTTPServer(("", 9835), Metrics).serve_forever()
