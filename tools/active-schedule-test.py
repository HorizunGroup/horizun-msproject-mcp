#!/usr/bin/env python3
"""Which schedule is "the one I have open in Project": named without ambiguity, or refused with the list.

With schedules open in Microsoft Project the agent could not tell which one was
active. project_health now marks the document in front and names activeSchedule; project_open with no
path (or path='active') opens it only when exactly one saved schedule is open, and otherwise refuses
with the candidates. No test may attach to a Project a person is using, so what Project has open is
described to the server through HORIZUN_MSPROJECT_TEST_OPEN_DOCUMENTS, honoured only with automation off.
The COM reading itself (ActiveProject, FullName, Subprojects) is live only.

    python tools/active-schedule-test.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_RELEASE = ROOT / "src" / "HorizunMsProjectMcp" / "bin" / "Release" / "net8.0"
_DEBUG = ROOT / "src" / "HorizunMsProjectMcp" / "bin" / "Debug" / "net8.0"
_NAME = "horizun-msproject-mcp.exe" if sys.platform == "win32" else "horizun-msproject-mcp"
EXE = _DEBUG / _NAME if (_DEBUG / _NAME).exists() else _RELEASE / _NAME

import os  # noqa: E402

BASE_ENV = {**os.environ}
passed = 0
failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    global passed
    if ok:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failures.append(name)
        print(f"  [FAIL] {name}{' -- ' + detail if detail else ''}")


class Mcp:
    def __init__(self, open_documents: dict | None, raw: str | None = None) -> None:
        # Automation off and the built-in engine: no server here may start or attach to Microsoft Project.
        env = {**BASE_ENV, "HORIZUN_MSPROJECT_COM": "off", "HORIZUN_MSPROJECT_ENGINE": "internal"}
        env.pop("HORIZUN_MSPROJECT_TEST_OPEN_DOCUMENTS", None)
        if open_documents is not None or raw is not None:
            env["HORIZUN_MSPROJECT_TEST_OPEN_DOCUMENTS"] = raw if raw is not None else json.dumps(open_documents)
        self.p = subprocess.Popen([str(EXE)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1, env=env)
        self.i = 0
        self.req("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "active-schedule-test", "version": "1"}})
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.p.stdin.flush()

    def req(self, method: str, params: dict) -> dict:
        self.i += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.i, "method": method, "params": params}) + "\n")
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("server closed the connection")
            if line.strip().startswith("{"):
                m = json.loads(line)
                if m.get("id") == self.i:
                    return m

    def call(self, tool: str, **args) -> tuple[bool, object]:
        """(ok, parsed result or error text)."""
        r = self.req("tools/call", {"name": tool, "arguments": args})
        if "error" in r:
            return False, json.dumps(r["error"])
        text = r["result"]["content"][0]["text"]
        if r["result"].get("isError"):
            return False, text
        return True, json.loads(text)

    def close(self) -> None:
        self.p.stdin.close()
        self.p.wait(timeout=30)


def doc(name: str, full: str | None, active: bool = False, saved: bool = True, subprojects: int = 0) -> dict:
    return {"name": name, "fullName": full, "active": active, "saved": saved, "subprojects": subprojects}


with tempfile.TemporaryDirectory() as tmp:
    # The server reports long paths; on CI the temp folder comes as a short 8.3 name (RUNNER~1).
    tmp = str(Path(tmp).resolve())
    a = str(Path(tmp) / "Obra A.xml")
    b = str(Path(tmp) / "Obra B.xml")
    c = str(Path(tmp) / "Obra C.xml")
    seed = Mcp(None)
    for path, name in ((a, "Obra A"), (b, "Obra B"), (c, "Obra C")):
        ok, opened = seed.call("project_open", path=path, create=True, name=name, startDate="2026-12-07")
        seed.call("tasks_write", handle=opened["handle"],
                  ops=[{"op": "create", "name": f"{name} tarea", "duration": "2d"}])
        seed.call("project_save", handle=opened["handle"], op="save")
    seed.close()

    def scenario(title: str, state: dict, expect_path: str | None, must_mention: list[str], notes: list[str] = ()):
        print(title)
        s = Mcp(state)
        try:
            ok, health = s.call("project_health")
            active = health.get("activeSchedule") if ok else None
            check("project_health reports activeSchedule", ok and isinstance(active, dict), str(health)[:200])
            if expect_path:
                check("activeSchedule names the file", (active or {}).get("path") == expect_path, str(active))
            else:
                check("activeSchedule names no file", active is not None and active.get("path") is None, str(active))
                problem = (active or {}).get("problem") or ""
                for word in must_mention:
                    check(f"activeSchedule problem mentions '{word}'", word in problem, problem)
            if any(d.get("active") for d in state.get("documents", [])):
                docs = health.get("openDocuments") or []
                marked = [d.get("name") for d in docs if d.get("active")]
                expected = [d["name"] for d in state["documents"] if d.get("active")]
                check("openDocuments marks the document in front", marked == expected, str(docs))

            for arg in ({}, {"path": "active"}):
                ok, opened = s.call("project_open", mode="readonly", **arg)
                label = "project_open " + ("without path" if not arg else "path='active'")
                if expect_path:
                    check(f"{label} opens it", ok and opened.get("path") == expect_path, str(opened)[:300])
                    joined = " ".join(opened.get("notes", [])) if ok else ""
                    check(f"{label} says which schedule it took", ok and "Opened the schedule you have open in Microsoft Project" in joined, joined)
                    for word in notes:
                        check(f"{label} notes '{word}'", word in joined, joined)
                else:
                    check(f"{label} is refused", not ok, str(opened)[:300])
                    for word in must_mention:
                        check(f"{label} refusal mentions '{word}'", word in str(opened), str(opened)[:400])
        finally:
            s.close()

    scenario("one saved schedule open", {"instances": 1, "documents": [doc("Obra A.xml", a, active=True)]}, a, [])
    scenario("one schedule with unsaved changes",
             {"instances": 1, "documents": [doc("Obra A.xml", a, active=True, saved=False)]}, a, [],
             notes=["unsaved changes"])
    scenario("one master project with subprojects",
             {"instances": 1, "documents": [doc("Obra A.xml", a, active=True, subprojects=2)]}, a, [],
             notes=["master project with 2 inserted subprojects"])
    scenario("two schedules open: refused with both, the one in front marked",
             {"instances": 1, "documents": [doc("Obra A.xml", a), doc("Obra B.xml", b, active=True)]}, None,
             ["2 schedules are open", "Obra A.xml", "Obra B.xml", "in front", "Ask which one",
              f"If the user means the one in front, pass path '{b}'"])
    scenario("a file plus the blank schedule Project opens with: the file is chosen",
             {"instances": 1, "documents": [doc("Proyecto1", "Proyecto1"), doc("Obra A.xml", a, active=True)]}, a, [])
    scenario("a file plus a never-saved schedule with work in it: refused",
             {"instances": 1, "documents": [doc("Proyecto1", "Proyecto1", active=True, saved=False),
                                            doc("Obra A.xml", a)]}, None,
             ["2 schedules are open", "Proyecto1", "never saved", "has no file yet"])
    scenario("three schedules open, one unsaved",
             {"instances": 1, "documents": [doc("Obra A.xml", a), doc("Obra B.xml", b, saved=False),
                                          doc("Obra C.xml", c, active=True)]}, None,
             ["3 schedules are open", "Obra C.xml", "unsaved changes"])
    scenario("one schedule never saved, with work in it",
             {"instances": 1, "documents": [doc("Proyecto1", "Proyecto1", active=True, saved=False)]},
             None, ["never been saved", "Proyecto1"])
    scenario("only the blank schedule Project starts with",
             {"instances": 1, "documents": [doc("Proyecto1", "Proyecto1", active=True)]},
             None, ["No schedule is open", "only the blank one"])
    scenario("one schedule in Project Online",
             {"instances": 1, "documents": [doc("Obra", "<>\\Obra", active=True)]}, None, ["Project Online"])
    scenario("two Project instances (one may be hidden)", {"instances": 2, "documents": [doc("Obra A.xml", a, active=True)]},
             None, ["2 separate instances", "Obra A.xml"])
    scenario("Project not running", {"instances": 0, "documents": []}, None, ["No schedule is open"])

    print("a path still wins over what Project has open")
    s = Mcp({"instances": 1, "documents": [doc("Obra A.xml", a), doc("Obra B.xml", b, active=True)]})
    ok, opened = s.call("project_open", path=c, mode="readonly")
    check("project_open with a path opens that path", ok and opened.get("path") == c, str(opened)[:200])
    ok, opened = s.call("project_open", path=b, mode="readonly")
    joined = " ".join(opened.get("notes", [])) if ok else str(opened)
    check("a path chosen from the list still warns it is open in Project", ok and "also open in Microsoft Project" in joined, joined)
    check("and does not promise Project will recalculate on open", ok and "recalculates when it next opens" not in joined
          and "keeps showing its own copy" in joined, joined)
    ok, opened = s.call("project_open", path=c, mode="readonly")
    joined = " ".join(opened.get("notes", [])) if ok else str(opened)
    check("a path not open in Project gets no such warning", ok and "also open in Microsoft Project" not in joined, joined)
    ok, err = s.call("project_open", create=True)
    check("create=true without a path is refused", not ok and "create=true needs the path" in str(err), str(err)[:200])
    s.close()

    print("a path with unsaved changes in Project gets the warning")
    s = Mcp({"instances": 1, "documents": [doc("Obra A.xml", a, saved=False), doc("Obra B.xml", b, active=True)]})
    ok, opened = s.call("project_open", path=a, mode="readonly")
    joined = " ".join(opened.get("notes", [])) if ok else str(opened)
    check("explicit path: unsaved changes in Project are flagged", ok and "unsaved changes" in joined, joined)
    s.close()

    print("a malformed test description is reported, not a crash")
    s = Mcp(None, raw="{not json")
    ok, health = s.call("project_health")
    problem = str((health.get("activeSchedule") or {}).get("problem")) if ok else str(health)
    check("project_health still answers and says the description is not valid", ok and "not valid" in problem, problem)
    s.close()

    print("with automation off and nothing described, nothing is guessed")
    s = Mcp(None)
    ok, health = s.call("project_health")
    check("activeSchedule has no file", ok and (health.get("activeSchedule") or {}).get("path") is None, str(health.get("activeSchedule")))
    ok, err = s.call("project_open")
    check("project_open without path is refused and asks for the path", not ok and "Pass the schedule's path" in str(err), str(err)[:300])
    s.close()

print()
total = passed + len(failures)
if failures:
    print(f"{len(failures)} of {total} checks failed")
    sys.exit(1)
print(f"{passed}/{total} active-schedule checks passed")
