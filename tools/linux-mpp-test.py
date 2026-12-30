#!/usr/bin/env python3
"""A schedule with colours on Linux: it opens, or the server names the package to install. It never dies.

Reading a colour loads a native graphics library that needs libfontconfig.so.1. Without it the whole
process used to end with a segmentation fault, and nothing here noticed: no Linux test opened a .mpp.
A .mpp always has colours; a Primavera file has them when an activity code does.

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
import threading
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "src" / "HorizunMsProjectMcp" / "bin" / "Debug" / "net8.0"
URL = ("https://raw.githubusercontent.com/joniles/mpxj/92faa9a8697b1e47f92c7e1cb59920b776b74266/"
       "junit/data/generated/task-durations/task-durations-project2013-mpp14.mpp")
SHA256 = "64a560f510d0d4874e478b56ba1fa0694769bc881548618147b79f388e403cd7"


XER = "\n".join((
    "ERMHDR\t8.4\t2015-02-24\tProject\tadmin\tadmin\tdbxDatabaseNoName\tProject Management\tUSD",
    "%T\tPROJECT", "%F\tproj_id\tproj_short_name\tplan_start_date\tlast_recalc_date",
    "%R\t1\tDEMO\t2027-02-01 08:00\t2027-02-01 08:00",
    "%T\tPROJWBS", "%F\twbs_id\tproj_id\tseq_num\tproj_node_flag\twbs_short_name\twbs_name\tparent_wbs_id",
    "%R\t10\t1\t1\tY\tDEMO\tDemo\t",
    "%T\tACTVTYPE", "%F\tactv_code_type_id\tactv_short_len\tseq_num\tactv_code_type\tproj_id\tactv_code_type_scope",
    "%R\t20\t10\t1\tPhase\t\tAS_Global",
    "%T\tACTVCODE", "%F\tactv_code_id\tparent_actv_code_id\tactv_code_type_id\tactv_code_name\tshort_name\tseq_num\tcolor",
    "%R\t30\t\t20\tFoundations\tFND\t1\t{color}",
    "%T\tTASK", "%F\ttask_id\tproj_id\twbs_id\ttask_code\ttask_name\ttask_type\tstatus_code\ttarget_drtn_hr_cnt\t"
    "remain_drtn_hr_cnt\ttarget_start_date\ttarget_end_date",
    "%R\t40\t1\t10\tA10\tFootings\tTT_Task\tTK_NotStart\t8\t8\t2027-02-01 08:00\t2027-02-01 17:00",
    "%E", ""))
PADDING = f"<!--{' ' * 512}-->"  # MPXJ needs 512 bytes to recognise a file
PMXML = """<?xml version="1.0" encoding="UTF-8"?>
<APIBusinessObjects xmlns="http://xmlns.oracle.com/Primavera/P6/V8.4/API/BusinessObjects">
<ActivityCodeType><ObjectId>1</ObjectId><Name>Phase</Name><Scope>Global</Scope></ActivityCodeType>
<ActivityCode><ObjectId>2</ObjectId><CodeTypeObjectId>1</CodeTypeObjectId><CodeValue>FND</CodeValue>\
<Description>Foundations</Description><Color>#FF0000</Color></ActivityCode>
<Project><ObjectId>3</ObjectId><Id>DEMO</Id><Name>Demo</Name></Project></APIBusinessObjects>""" + PADDING

MSPDI = """<?xml version="1.0" encoding="UTF-8"?>
<Project xmlns="http://schemas.microsoft.com/project"><Name>Demo</Name><StartDate>2027-02-01T08:00:00</StartDate><Tasks><Task>\
<UID>1</UID><ID>1</ID><Name>Footings</Name><OutlineLevel>1</OutlineLevel><Start>2027-02-01T08:00:00</Start>\
<Finish>2027-02-01T17:00:00</Finish><Duration>PT8H0M0S</Duration></Task></Tasks></Project>""" + PADDING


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
    with zipfile.ZipFile(work / "sample.zip", "w") as archive:
        archive.writestr("sample.mpp", data)
    (work / "colour.xer").write_text(XER.replace("{color}", "FF0000"), encoding="utf-8")
    (work / "colour.pmxml").write_text(PMXML, encoding="utf-8")
    (work / "plain.xer").write_text(XER.replace("{color}", ""), encoding="utf-8")
    (work / "project.xml").write_text(MSPDI, encoding="utf-8")
    if image:
        command = ["docker", "run", "-i", "--rm", "-v", f"{BIN}:/app:ro", "-v", f"{work}:/data:ro",
                   image, "dotnet", "/app/horizun-msproject-mcp.dll"]
        folder = "/data"
    else:
        command, folder = [str(BIN / "horizun-msproject-mcp")], str(work)

    server = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    watchdog = threading.Timer(120, server.kill)  # a hang fails the test instead of holding the job
    watchdog.start()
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
                return message.get("result") or {"isError": True, "content": [{"text": str(message.get("error"))}]}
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
        for name in ("sample.mpp", "renamed.xml", "sample.zip", "colour.xer", "colour.pmxml", "plain.xer", "project.xml"):
            ok, text = call("project_open", path=f"{folder}/{name}", mode="readonly")
            if image and name not in ("plain.xer", "project.xml"):
                check(f"{name} is refused with the package to install", not ok and "libfontconfig1" in text, text[:160])
            else:
                check(f"{name} opens with its tasks", ok and json.loads(text)["tasks"] > 0 or ok and name == "colour.pmxml",
                      "" if ok else text[:160])
        ok, text = call("project_health")
        check("the server is still answering", ok, "" if ok else text)
    finally:
        try:
            server.stdin.close()
        except OSError:
            pass
        try:
            server.wait(timeout=30)
        except subprocess.TimeoutExpired:
            server.kill()
        watchdog.cancel()
        shutil.rmtree(work, ignore_errors=True)

    print("OK" if not failures else f"{failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
