# Horizun MS Project MCP: an MCP server that lets an AI agent read, audit and update Microsoft Project schedules

**Horizun MS Project MCP** is an open-source Model Context Protocol (MCP) server for **Microsoft Project** schedules. It lets an AI agent in Claude, ChatGPT or Codex read, audit and update a `.mpp`, an MSPDI `.xml` or a Primavera `.xer`: critical path, DCMA 14-point check, earned value and what-if dates. Made for construction and engineering planners by Horizun Group (Miami, USA). MIT licence. Runs on Windows and Linux.

![Horizun MS Project MCP connects Claude, ChatGPT or Codex to schedule files and to Microsoft Project](docs/img/how-it-works.svg)

**v1.6.4** · 27 tools · Windows and Linux · Claude Desktop, Claude Code, Codex and ChatGPT · December 2026 · *[Español](README.es.md)*

**[Download](https://github.com/HorizunGroup/horizun-msproject-mcp/releases/latest)** · [Install guide](docs/INSTALL.md) · [Reference](docs/REFERENCE.md) · [Pro edition](https://horizunhub.com/en/apps/horizun-msproject-mcp-pro/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp)

[![NuGet](https://img.shields.io/nuget/v/HorizunMsProjectMcp.svg)](https://www.nuget.org/packages/HorizunMsProjectMcp)
[![HorizunGroup/horizun-msproject-mcp MCP server](https://glama.ai/mcp/servers/HorizunGroup/horizun-msproject-mcp/badges/score.svg)](https://glama.ai/mcp/servers/HorizunGroup/horizun-msproject-mcp)

<!-- mcp-name: io.github.HorizunGroup/horizun-msproject-mcp -->
<!-- The registry verifies ownership by finding that name in the published package's README.
     The README packed into the NuGet package is packaging/nuget/README.md, which carries the
     same marker; packaging-test.py checks both. -->

You ask the way you would ask a planner. When the agent changes something, the server reads the file back and reports only what actually changed.

## What you can ask an AI agent about a Microsoft Project schedule

- "Open `C:\obras\edificio.mpp` and tell me which tasks are on the critical path."
- "Run the DCMA 14-point check and explain each failure in plain words."
- "We are at 30 June. How far behind are we, and what are SPI and CPI?"
- "Which resources are overallocated next month?"
- "If excavation slips two weeks, what happens to the finish date?"
- "Add a 5-day curing task after the third-floor slab and link it finish-to-start."
- "Learn from these three finished projects and draft the schedule for the new tower."

## Install Horizun MS Project MCP in three steps

1. Install the [.NET 8 SDK](https://dotnet.microsoft.com/download) if you don't have it.
2. Install the server:

   ```bash
   dotnet tool install -g HorizunMsProjectMcp
   ```

3. Connect your client:

| Client | Do this |
|---|---|
| **Claude Desktop** | Download the `.mcpb` from [Releases](https://github.com/HorizunGroup/horizun-msproject-mcp/releases/latest) and drop it on **Settings → Extensions**. It installs the server itself, so you can skip step 2. |
| **Claude Code** | `claude mcp add horizun-msproject-mcp -- horizun-msproject-mcp` |
| **Codex** | `codex mcp add horizun-msproject-mcp -- horizun-msproject-mcp` |
| **ChatGPT** | Needs an HTTPS bridge in front of the stdio server. [How, and what to weigh first.](docs/INSTALL.md#chatgpt) |

Then ask the agent to call `project_health`: it says which backend you are on and what it can do. Every client, the plugin route and uninstall: [docs/INSTALL.md](docs/INSTALL.md). To update: `dotnet tool update -g HorizunMsProjectMcp`.

## Compatibility: operating systems, formats and AI clients

As of December 2026:

| | |
|---|---|
| Operating system | Windows or Linux. On Linux, also install `libfontconfig1` (Debian and Ubuntu: `sudo apt install libfontconfig1`); opening a `.mpp` needs it |
| Runtime | .NET 8 SDK. No Java |
| Microsoft Project | Optional. With Project desktop installed on Windows, Project itself calculates the dates and the server saves native `.mpp` |
| Reads | `.mpp`, `.mpt`, `.mpx`, MSPDI `.xml`, Primavera `.xer` and `.pmxml`, Asta `.pp`, Planner, GanttProject |
| Writes | MSPDI `.xml`, `.mpx`, Primavera `.xer` and `.pmxml`, JSON, CSV, a Power BI dataset, and native `.mpp` where Project is installed |
| AI clients | Claude Desktop, Claude Code, Codex, ChatGPT (through an HTTPS bridge) and any MCP client over stdio |

## What the 27 tools cover

| Area | What the agent can do |
|---|---|
| Reading | Tasks, links, resources and time-phased data, filtered and paged |
| Analysis | Critical path, float, driving path, overallocation, DCMA 14-point assessment, baseline comparison, earned value (SPI, CPI, EAC, TCPI) |
| Writing | Tasks, links, resources and calendars in batches, each rehearsed as a dry run and read back after it is applied |
| Planning | Recovery options with the finish date each one produces, scenarios, target dates, missing logic, drafts learned from finished schedules |
| Project control | Schedule risk by Monte Carlo, period status report, cost-loaded baseline, change log, look-ahead |
| Interop | CSV, JSON, MSPDI, Primavera, a Power BI dataset and a BIM bridge that ties tasks to model elements for 4D |

Tool by tool: [reference](docs/REFERENCE.md#the-27-tools).

## Community and Pro editions

This repository is the Community edition: free, open source, MIT licence, 27 tools. [Horizun MS Project MCP Pro](https://horizunhub.com/en/apps/horizun-msproject-mcp-pro/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp) has 36 tools and works inside Microsoft Project the way a planner does: progress by period, baselines, leveling, your office's custom fields, views and several projects at once. It installs with [Horizun Suite](https://horizunhub.com/en/apps/horizun-suite/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp) and is included in the [Horizun Pro plan](https://horizunhub.com/en/pricing/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## MS Project next to Revit, Navisworks, Civil 3D and Power BI

Horizun makes one MCP server per application. They exchange files in a defined format that the agent carries from one to the next: this server ties schedule tasks to [Horizun Revit MCP](https://github.com/HorizunGroup/horizun-revit-mcp) elements by a shared code, proposes durations from model quantities and produces the per-element dates for 4D in Navisworks and the dataset for [Horizun PBI MCP](https://github.com/HorizunGroup/horizun-pbi-mcp). Which connections are tested live: [Horizun ecosystem](https://horizunhub.com/en/ecosystem/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## Security and privacy

- **No network calls and no telemetry.** The server runs as a child process of your MCP client over stdio. It opens no port.
- **It touches the files you name.** It reads and writes with the permissions of your account and does not search your disk. If you have Project open, it never closes your documents.
- **Signed builds.** The server's DLL is signed by HORIZUN GROUP S.A.S. with a Certum code-signing certificate.

Results go to the AI client you connected, under its terms. Detail: [what leaves your PC](docs/REFERENCE.md#security-what-leaves-your-pc) · [SECURITY.md](SECURITY.md).

## Courses

Horizun Academy teaches this MCP in Spanish: [Opera agentes en Microsoft Project](https://horizunhub.com/academia/microsoft-project-con-ia/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp), with a verifiable certificate. Free with an account: level 1 of [Opera agentes de IA desde cero](https://horizunhub.com/academia/agentes-ia-desde-cero/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## FAQ

### What is an MCP server for Microsoft Project?

It is a program that connects an AI assistant to Microsoft Project schedules through the Model Context Protocol (MCP), the open standard AI clients use to call tools. With one installed, the assistant opens the schedule file and works on its tasks, links and dates instead of answering from a screenshot. Horizun MS Project MCP is one, with 27 tools.

### Can Claude or ChatGPT read a .mpp file?

Yes, with an MCP server. Horizun MS Project MCP opens `.mpp`, `.mpt`, MSPDI `.xml` and Primavera `.xer` files and returns tasks, links, resources and time-phased data to Claude, Codex or ChatGPT. Claude Desktop installs it from a `.mcpb` file; ChatGPT needs an HTTPS bridge in front of the local server.

### Do I need Microsoft Project installed?

No. Without Project, reading, analysis, the DCMA check and earned value use the dates already in the file. That works on Windows and on Linux. With Project desktop installed on Windows, Project itself calculates the dates after each change and the server can save a native `.mpp`. No Project licence is needed to audit a schedule.

### Can an AI run a DCMA 14-point check on my schedule?

Yes. The `schedule_qa` tool runs the DCMA 14-point assessment on the open schedule: missing logic, leads, lags, relationship types, hard constraints, high float, negative float, high duration, invalid dates, resources, missed tasks, the critical path test, CPLI and BEI. The agent then explains each failed check and names the tasks behind it.

### Can the AI change my schedule, and how do I know what changed?

Yes. Writes default to a dry run that applies the batch to a copy, reschedules it and reports the tasks moved and the new finish date. When you apply it, the server reads the schedule back and reports each field as applied or rejected with the reason. Saving over an existing baseline is refused unless you ask for it.

### Does it work with Primavera P6?

It reads Primavera `.xer` and `.pmxml` files and writes both formats, so a P6 schedule can be audited, analysed and exported without Primavera installed. It does not connect to a P6 database or to Primavera Cloud: it works on exported files.

### Is Horizun MS Project MCP free?

Yes. The Community edition in this repository is free and open source under the MIT licence. It installs as a .NET tool from NuGet or as a Claude Desktop extension from the GitHub releases. A paid Pro edition with 36 tools comes with the Horizun Pro plan.

### Does my schedule leave my computer?

The server sends nothing anywhere: it makes no network calls and has no telemetry. What a tool returns, such as task names, dates and costs, goes to the AI client you connected and from there to its model provider. Treat it like pasting the schedule into the chat.

### Who makes Horizun MS Project MCP?

Horizun Group, a digital engineering firm for construction based in Miami, USA, operating since 2018. It also makes MCP servers for Autodesk Revit, Navisworks, Civil 3D and Power BI, all at [horizunhub.com](https://horizunhub.com/en/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## Documentation

| Document | What it covers |
|---|---|
| [Install guide](docs/INSTALL.md) | Each client, configuration, verification, uninstall |
| [Reference](docs/REFERENCE.md) | The 27 tools, the two contracts, capability matrix, formats, source layout |
| [Dates: Microsoft Project's own](docs/REFERENCE.md#dates-microsoft-projects-own) | Who calculates the dates with and without Project, and the limits of the built-in engine |
| [Build and test from source](docs/REFERENCE.md#build-and-test-from-source) | The test suites and what each one proves |
| [Design of the tool surface](DESIGN-TOOL-SURFACE.md) · [benchmark](BENCHMARK-MCP-MSPROJECT.md) | Why 27 tools, and the survey behind it |
| [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | Contracts a change must keep; release history |

Try it on [Glama](https://glama.ai/mcp/servers/HorizunGroup/horizun-msproject-mcp) with the [MCP Inspector](https://glama.ai/mcp/inspector).

## Licence and trademarks

MIT. See [LICENSE](LICENSE) and [NOTICE](NOTICE): MPXJ is LGPL-2.1-or-later and its assemblies ship inside the package. Microsoft and Microsoft Project are trademarks of the Microsoft group of companies; Primavera is a trademark of Oracle. Horizun MS Project MCP is not affiliated with or endorsed by them.
