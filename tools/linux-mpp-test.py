#!/usr/bin/env python3
"""A .mpp on Linux: it opens, or the server refuses it with the package to install. It never dies.

Reading a .mpp loads a native graphics library that needs libfontconfig.so.1. Without it the whole
process used to end with a segmentation fault, and nothing here noticed: no Linux test opened a .mpp.

    python tools/linux-mpp-test.py                 # this machine has fontconfig: the file must open
    python tools/linux-mpp-test.py --image <img>   # the server runs in a container without it

The .mpp is one of MPXJ's own public test files, downloaded at a fixed commit and checked by SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "src" / "HorizunMsProjectMcp" / "bin" / "Debug" / "net8.0"
URL = ("https://raw.githubusercontent.com/joniles/mpxj/92faa9a8697b1e47f92c7e1cb59920b776b74266/"
       "junit/data/generated/task-durations/task-durations-project2013-mpp14.mpp")
SHA256 = "64a560f510d0d4874e478b56ba1fa0694769bc881548618147b79f388e403cd7"


def main() -> int:
    image = sys.argv[sys.argv.index("--image") + 1] if "--image" in sys.argv else None
    failures = 0

    def check(label: str, ok: bool, detail: str = "") -> None:
        nonlocal failures
        failures += not ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}{f': {detail}' if detail else ''}")

    data = urllib.request.urlopen(URL, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        print("FAIL  the downloaded .mpp is not the expected file", file=sys.stderr)
        return 1

    work = Path(tempfile.mkdtemp(prefix="hz-linux-mpp-"))
    (work / "sample.mpp").write_bytes(data)
    (work / "renamed.xml").write_bytes(data)  # recognised by content, not by extension
    if image:
        command = ["docker", "run", "-i", "--rm", "-v", f"{BIN}:/app:ro", "-v", f"{work}:/data:ro",
                   image, "dotnet", "/app/horizun-msproject-mcp.dll"]
        folder = "/data"
    else:
        command, folder = [str(BIN / "horizun-msproject-mcp")], str(work)

    server = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    last = 0

    def request(method: str, params: dict) -> dict | None:
        """The result, or None when the server is gone."""
        nonlocal last
        last += 1
        try:
            server.stdin.write(json.dumps({"jsonrpc": "2.0", "id": last, "method": method, "params": params}) + "\n")
            server.stdin.flush()
        except OSError:
            return None
        for line in server.stdout:
            message = json.loads(line)
            if message.get("id") == last:
                return message.get("result")
        return None

    def call(tool: str, **arguments) -> tuple[bool, str]:
        result = request("tools/call", {"name": tool, "arguments": arguments})
        if result is None:
            return False, "the server died"
        return not result.get("isError", False), result["content"][0]["text"]

    try:
        request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "linux-mpp-test", "version": "1.0"}})
        server.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
        print(f"server in {image or 'this machine'}:")
        for name in ("sample.mpp", "renamed.xml"):
            ok, text = call("project_open", path=f"{folder}/{name}", mode="readonly")
            if image:
                check(f"{name} is refused with the package to install", not ok and "libfontconfig1" in text, text[:160])
            else:
                check(f"{name} opens", ok, text[:160])
                check(f"{name} has tasks", ok and json.loads(text)["tasks"] > 0)
        ok, text = call("project_health")
        check("the server is still answering", ok, "" if ok else text)
    finally:
        try:
            server.stdin.close()
        except OSError:
            pass
        server.wait(timeout=30)
        shutil.rmtree(work, ignore_errors=True)

    print("OK" if not failures else f"{failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
