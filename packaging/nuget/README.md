# Horizun MS Project MCP

<!-- mcp-name: io.github.HorizunGroup/horizun-msproject-mcp -->

An MCP server for Microsoft Project schedules. Connect it to Claude, Codex or another MCP client
and ask about a `.mpp`, an MSPDI `.xml` or a Primavera `.xer` the way you would ask a planner:
where the critical path runs, whether the schedule passes a DCMA audit, how far behind it is.
When the agent changes something, the server reads the file back and reports only what actually
changed.

Made by [Horizun Group](https://horizunhub.com/ia/). MIT licence. The source code is at
[github.com/HorizunGroup/horizun-msproject-mcp](https://github.com/HorizunGroup/horizun-msproject-mcp).

## Install in three steps

1. Install the [.NET 8 SDK](https://dotnet.microsoft.com/download) if you don't have it.
2. Install the server:

   ```
   dotnet tool install -g HorizunMsProjectMcp
   ```

3. Connect your client. In Claude Code: `claude mcp add horizun-msproject-mcp -- horizun-msproject-mcp`.
   In Codex: `codex mcp add horizun-msproject-mcp -- horizun-msproject-mcp`. For Claude Desktop, download
   the `.mcpb` file from the [latest release](https://github.com/HorizunGroup/horizun-msproject-mcp/releases/latest)
   and drop it on Settings → Extensions; it installs the server itself, so you can skip step 2.

Other clients, and how to uninstall: [install guide](https://github.com/HorizunGroup/horizun-msproject-mcp/blob/main/docs/INSTALL.md).
To update: `dotnet tool update -g HorizunMsProjectMcp`.

## What you can ask

- "Open `C:\obras\edificio.mpp` and tell me which tasks are on the critical path."
- "Run the DCMA 14-point check and explain each failure in plain words."
- "We are at 30 June. How far behind are we, and what are SPI and CPI?"
- "Which resources are overallocated next month?"
- "If excavation slips two weeks, what happens to the finish date?"
- "Add a 5-day curing task after the third-floor slab and link it finish-to-start."
- "Compare the current schedule with the baseline and list the tasks that moved most."

## Requirements

| | |
|---|---|
| Operating system | Windows or Linux. On Linux, also install `libfontconfig1`; opening a `.mpp` needs it. |
| Runtime | .NET 8 SDK. No Java. |
| Microsoft Project | Optional. Without it, reading, analysis, DCMA and earned value use the dates already in the file, and a built-in engine can reschedule when you ask. With Project desktop installed on Windows, Project itself calculates the dates and the server can save native `.mpp`. |
| Formats | Read: `.mpp`, `.mpt`, `.mpx`, MSPDI `.xml`, Primavera `.xer` and PMXML, Asta, GNOME Planner, GanttProject and others, through [MPXJ](https://www.mpxj.org/). Write: MSPDI `.xml`, `.mpx`, `.xer`, PMXML, JSON, CSV, and `.mpp` when Project is installed. |

## What it does

27 tools in seven groups:

- **Session**: `project_health` checks whether Microsoft Project is installed and whether it actually starts, and says how to fix it if it doesn't.
- **Reading**: tasks, links, resources and time-phased values, filtered and paged.
- **Analysis**: critical path and float, DCMA 14-point assessment, earned value against the baseline.
- **Writing**: tasks, links, resources, calendars and progress updates, plus levelling when Microsoft Project is installed. Every write is read back before it is reported.
- **Planning**: recovery options tried on a copy and measured, what-if scenarios, target dates, missing-logic detection, and draft schedules learned from past projects.
- **Project control**: Monte Carlo schedule risk, period status reports, cost-loaded baselines, change log, and look-ahead planning.
- **Interop**: export to CSV, JSON, MSPDI, Primavera XER and PMXML, a Power BI dataset, and native `.mpp` when Project is installed; import updates from CSV or JSON, planned before they are written; and a BIM bridge that ties tasks to model elements by code.

The full tool list, with the limits of each one, is in the
[repository README](https://github.com/HorizunGroup/horizun-msproject-mcp#readme).

## Security: what leaves your PC

- **The server makes no network calls and has no telemetry.** It runs as a child process of your
  MCP client over stdio. It opens no port and listens on nothing.
- **Your AI client does see the results.** Whatever the server returns (task names, dates, costs)
  goes to the client, and the client sends it to its model provider. Treat it like pasting the
  schedule into the chat.
- **File access**: the server reads and writes the files the client names, with the permissions of
  your account. It does not search your disk on its own. An agent asked to "open the schedule" can
  open any file you could. Besides the files you name, it writes temporary copies in your temp folder
  and, next to the schedule, a `.hzpmo.json` history file, a `.hzbim.json` file when you link tasks to
  a model, and, if a `.mpp` save fails its check, the rejected copy for you to inspect.
- **Microsoft Project**: on Windows, the server drives Project through COM under your account. If
  Project is not running, it starts a hidden instance and quits it when done. If you already have
  Project open, it works beside your documents and never closes them.
- **Installation**: `dotnet tool install` downloads the package from nuget.org, nothing else.
- **Dependencies**: schedule files are parsed by MPXJ.Net, kept on a version with no known
  advisories (16.11.0 at the time of writing).
- **Signed builds**: the server's DLL is signed by HORIZUN GROUP S.A.S. with a Certum code-signing
  certificate. You can check it with `Get-AuthenticodeSignature` in PowerShell.
- **Publishing**: releases reach NuGet through
  [Trusted Publishing](https://learn.microsoft.com/en-us/nuget/nuget-org/trusted-publishing) from
  GitHub Actions, with no long-lived API key.

To report a vulnerability, use the
[private advisory form](https://github.com/HorizunGroup/horizun-msproject-mcp/security/advisories/new).

## Licence

MIT. It bundles MPXJ.Net (LGPL-2.1-or-later) and IKVM (zlib licence; its Java class library is GPL-2.0 with the Classpath exception). See the `NOTICE` file in the package.
