using System.Diagnostics;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text.Json;

namespace Horizun.ProjectMcp.Backends;

/// <summary>A document open in the user's Microsoft Project, as project_health reports it.</summary>
public sealed record OpenProjectDocument
{
    public string? Name { get; init; }
    public string? FullName { get; init; }

    /// <summary>False when it has unsaved changes.</summary>
    public bool? Saved { get; init; }

    /// <summary>True for the document Microsoft Project reports as its ActiveProject (the one in front).</summary>
    public bool Active { get; init; }

    /// <summary>"file" (a path on disk), "unsaved" (never saved, no path) or "cloud" (Project Online or Server, or a URL).</summary>
    public string Kind { get; init; } = "file";

    /// <summary>Opened read-only in Project.</summary>
    public bool? ReadOnly { get; init; }

    /// <summary>Inserted subprojects; more than zero means a master project.</summary>
    public int? Subprojects { get; init; }

    public static string KindOf(string? fullName)
    {
        if (string.IsNullOrWhiteSpace(fullName))
        {
            return "unsaved";
        }

        var name = fullName.Trim();
        // Project Online and Project Server name their documents "<>" + "\" + name; SharePoint and OneDrive by URL.
        if (name.StartsWith("<>", StringComparison.Ordinal)
            || name.StartsWith("http://", StringComparison.OrdinalIgnoreCase)
            || name.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
        {
            return "cloud";
        }

        return System.IO.Path.IsPathFullyQualified(name) ? "file" : "unsaved";
    }
}

/// <summary>
/// Which schedule the user means by "the one I have open". Answered only when there is exactly one
/// answer: a person with two schedules open, two Project processes, or a schedule that exists only in
/// Project's memory or in the cloud gets the list and the reason, never a guess.
/// </summary>
public sealed record ActiveSchedule
{
    /// <summary>The file to open; null when it could not be chosen without guessing.</summary>
    public string? Path { get; init; }

    public string? Name { get; init; }

    /// <summary>False when Project holds changes that are not in the file yet.</summary>
    public bool? Saved { get; init; }

    public int? Subprojects { get; init; }

    /// <summary>Why no schedule was chosen; null when one was.</summary>
    public string? Problem { get; init; }

    /// <summary>The user's documents open in Project, the active one marked.</summary>
    public IReadOnlyList<OpenProjectDocument> Candidates { get; init; } = Array.Empty<OpenProjectDocument>();
}

/// <summary>
/// The schedules open in the user's own Microsoft Project, and which one is meant, read without changing
/// anything in it. HORIZUN_MSPROJECT_COM=off keeps this reading away from Project.
/// </summary>
public static class ProjectDocuments
{
    private const string ProgId = "MSProject.Application";
    private const string ProcessName = "WINPROJ";

    public static bool ComDisabled =>
        Environment.GetEnvironmentVariable("HORIZUN_MSPROJECT_COM")?.Trim().ToLowerInvariant() is "off" or "0" or "false";

    /// <summary>
    /// The documents open in the user's running Microsoft Project, read without touching it: attached
    /// through the running-object table (never started), no window shown or hidden, nothing opened,
    /// saved or closed, never quit, and every COM reference released. Null with a reason when they
    /// cannot be read; an empty list when Project is not running.
    /// </summary>
    public static (IReadOnlyList<OpenProjectDocument>? Documents, IReadOnlyList<int> Pids, string? Reason) ReadOpenDocuments(
        int timeoutSeconds = 15)
    {
        if (ComDisabled && TestOpenDocuments() is { } fake)
        {
            return fake;
        }

        var pids = OperatingSystem.IsWindows() ? RunningPids() : new List<int>();
        if (ComDisabled)
        {
            return (null, pids, "Microsoft Project automation is switched off on this server (HORIZUN_MSPROJECT_COM=off), "
                                + "so the documents open in Project were not read.");
        }

        if (!OperatingSystem.IsWindows())
        {
            return (null, pids, "Microsoft Project runs only on Windows.");
        }

        if (pids.Count == 0)
        {
            return (Array.Empty<OpenProjectDocument>(), pids, "Microsoft Project is not running.");
        }

        // Attached only when a person has a Project window open. A hidden instance alone (an automation
        // Project orphaned by a killed client) is never attached: releasing the last reference to one can
        // make it quit, and it holds no document of the user's.
        if (VisiblePids().Count == 0)
        {
            return (null, pids, $"Microsoft Project is running without a window (PID {string.Join(", ", pids)}) — "
                                + "an automation instance, not one a person has open. It was not attached, so it is "
                                + "left exactly as it is; if it is left over, end WINPROJ.EXE with that PID.");
        }

        IReadOnlyList<OpenProjectDocument>? documents = null;
        string? reason = null;
        // On its own STA thread with a time limit: a Project showing a dialog does not answer, and the
        // health check must not hang on it.
        var thread = new Thread(() =>
        {
            try
            {
                documents = ListOpenDocuments();
            }
            catch (Exception ex)
            {
                reason = $"The documents open in Microsoft Project (PID {string.Join(", ", pids)}) could not be read: "
                         + ProjectAutomation.Describe(ex).Message;
            }
        })
        {
            IsBackground = true,
            Name = "horizun-msproject-open-documents",
        };
        thread.SetApartmentState(ApartmentState.STA);
        thread.Start();
        if (!thread.Join(TimeSpan.FromSeconds(timeoutSeconds)))
        {
            return (null, pids, $"Microsoft Project (PID {string.Join(", ", pids)}) did not answer within {timeoutSeconds} seconds — "
                                + "it may be showing a dialog. Nothing was changed in it.");
        }

        return documents is null
            ? (null, pids, reason ?? "The documents open in Microsoft Project could not be read.")
            : (documents, pids, null);
    }

    /// <param name="given">An instance this server already holds (the live self-check's own hidden Project);
    /// null to attach to the user's through the running-object table.</param>
    internal static List<OpenProjectDocument> ListOpenDocuments(object? given = null)
    {
        object? app = given;
        object? projects = null;
        var items = new List<object>();
        try
        {
            if (app is null)
            {
                Marshal.ThrowExceptionForHR(CLSIDFromProgID(ProgId, out var clsid));
                GetActiveObject(ref clsid, IntPtr.Zero, out app);

                // The running-object table hands back whichever Project registered first. If that is a hidden
                // automation instance and not the window the person is looking at, its documents are not theirs.
                if (app.GetType().InvokeMember("Visible", BindingFlags.GetProperty, null, app, null) is false)
                {
                    throw new McpToolException(
                        "The Microsoft Project that answered is a hidden automation instance, not the window a person "
                        + "has open, so its documents were not read.");
                }
            }

            projects = app.GetType().InvokeMember("Projects", BindingFlags.GetProperty, null, app, null)
                       ?? throw new McpToolException("Microsoft Project returned no Projects collection.");
            var count = Convert.ToInt32(projects.GetType().InvokeMember("Count", BindingFlags.GetProperty, null, projects, null));
            string? activeFullName = null;
            try
            {
                var active = app.GetType().InvokeMember("ActiveProject", BindingFlags.GetProperty, null, app, null);
                if (active is not null)
                {
                    items.Add(active);
                    activeFullName = active.GetType().InvokeMember("FullName", BindingFlags.GetProperty, null, active, null)?.ToString();
                }
            }
            catch
            {
                // No document is active (Project on its start screen): nothing is marked active.
            }

            var result = new List<OpenProjectDocument>();
            for (var i = 1; i <= count; i++)
            {
                var item = projects.GetType().InvokeMember("Item", BindingFlags.GetProperty, null, projects, new object[] { i });
                if (item is null)
                {
                    continue;
                }

                items.Add(item);
                string? Read(string property)
                {
                    try
                    {
                        return item.GetType().InvokeMember(property, BindingFlags.GetProperty, null, item, null)?.ToString();
                    }
                    catch
                    {
                        return null;
                    }
                }

                // This server's own working copies (hzpm-…) are not the user's documents.
                if (Read("Name") is { } own && own.StartsWith("hzpm-", StringComparison.OrdinalIgnoreCase))
                {
                    continue;
                }

                int? subprojects = null;
                try
                {
                    var collection = item.GetType().InvokeMember("Subprojects", BindingFlags.GetProperty, null, item, null);
                    if (collection is not null)
                    {
                        items.Add(collection);
                        subprojects = Convert.ToInt32(
                            collection.GetType().InvokeMember("Count", BindingFlags.GetProperty, null, collection, null));
                    }
                }
                catch
                {
                    // Not readable: left unknown rather than reported as zero.
                }

                var fullName = Read("FullName");
                result.Add(new OpenProjectDocument
                {
                    Name = Read("Name"),
                    FullName = fullName,
                    Saved = bool.TryParse(Read("Saved"), out var saved) ? saved : null,
                    ReadOnly = bool.TryParse(Read("ReadOnly"), out var readOnly) ? readOnly : null,
                    Active = activeFullName is not null
                             && string.Equals(fullName, activeFullName, StringComparison.OrdinalIgnoreCase),
                    Kind = OpenProjectDocument.KindOf(fullName),
                    Subprojects = subprojects,
                });
            }

            return result;
        }
        finally
        {
            foreach (var item in items)
            {
                Release(item);
            }

            Release(projects);
            if (given is null)
            {
                Release(app);
            }
        }

        static void Release(object? com)
        {
            try
            {
                if (com is not null && Marshal.IsComObject(com))
                {
                    Marshal.ReleaseComObject(com);
                }
            }
            catch
            {
                // Best effort.
            }
        }
    }

    [DllImport("ole32.dll")]
    private static extern int CLSIDFromProgID([MarshalAs(UnmanagedType.LPWStr)] string progId, out Guid clsid);

    [DllImport("oleaut32.dll", PreserveSig = false)]
    private static extern void GetActiveObject(
        ref Guid clsid, IntPtr reserved, [MarshalAs(UnmanagedType.IUnknown)] out object instance);

    private static List<int> RunningPids() => Processes(_ => true);

    /// <summary>The WINPROJ processes with a visible main window: a Project a person is using. A hidden
    /// automation instance (ours, or one orphaned by a killed client) has none.</summary>
    internal static List<int> VisiblePids() => Processes(p => p.MainWindowHandle != IntPtr.Zero);

    private static List<int> Processes(Func<Process, bool> keep)
    {
        var pids = new List<int>();
        // Only this Windows session's: another user's Project on a shared or remote-desktop PC is not reachable
        // through this session's running-object table and is none of this server's business.
        var session = Process.GetCurrentProcess().SessionId;
        foreach (var process in Process.GetProcessesByName(ProcessName))
        {
            using (process)
            {
                try
                {
                    if (process.SessionId == session && keep(process))
                    {
                        pids.Add(process.Id);
                    }
                }
                catch
                {
                    // Exited while being read.
                }
            }
        }

        return pids;
    }

    private const string TestOpenDocumentsVariable = "HORIZUN_MSPROJECT_TEST_OPEN_DOCUMENTS";
    private static int? _testInstances;

    /// <summary>
    /// The schedule open in the user's Microsoft Project, read without touching it (see ReadOpenDocuments).
    /// </summary>
    public static ActiveSchedule ResolveActiveSchedule()
    {
        var (documents, _, reason) = ReadOpenDocuments();
        return ChooseActiveSchedule(documents, ProjectInstanceCount(), reason);
    }

    /// <summary>
    /// Running WINPROJ processes, hidden ones included: the running-object table hands back whichever one
    /// registered first, so with two of them there is no telling whose documents were read.
    /// </summary>
    public static int ProjectInstanceCount() =>
        _testInstances ?? (ComDisabled || !OperatingSystem.IsWindows() ? 0 : RunningPids().Count);

    /// <summary>
    /// The notes project_open adds when the file it opens is also open in the user's Project: changes there
    /// that the file does not have, and that saving from both sides makes one overwrite the other.
    /// </summary>
    public static IReadOnlyList<string> NotesForFileOpenInProject(string fullPath, IReadOnlyList<OpenProjectDocument>? documents)
    {
        var match = documents?.FirstOrDefault(d =>
            d.Kind == "file" && string.Equals(d.FullName, fullPath, StringComparison.OrdinalIgnoreCase));
        if (match is null)
        {
            return Array.Empty<string>();
        }

        var notes = new List<string>
        {
            "This file is also open in Microsoft Project. Save changes in one place only: whichever saves last "
            + "overwrites the other.",
        };
        if (match.Saved == false)
        {
            notes.Add("Microsoft Project has unsaved changes in this schedule. This handle has the file as last saved, "
                      + "without them; save in Project and open it again to include them.");
        }

        if (match.Subprojects > 0)
        {
            notes.Add($"It is a master project with {match.Subprojects} inserted subprojects. This handle reads the master "
                      + "file; open each subproject by its path to work on its tasks.");
        }

        return notes;
    }

    public static ActiveSchedule ChooseActiveSchedule(
        IReadOnlyList<OpenProjectDocument>? documents, int projectInstances, string? reason)
    {
        if (documents is null)
        {
            return new ActiveSchedule
            {
                Problem = (reason ?? "The documents open in Microsoft Project could not be read.")
                          + " Pass the schedule's path instead.",
            };
        }

        if (projectInstances > 1)
        {
            return new ActiveSchedule
            {
                Candidates = documents,
                Problem = $"Microsoft Project is running as {projectInstances} separate instances (some may be hidden), and "
                          + "only one of them can be read, so which schedule is meant cannot be told. Pass the schedule's path, "
                          + "or ask the user to close the extra Microsoft Project (a hidden one may be left over from "
                          + "automation) and try again"
                          + (documents.Count > 0 ? $"; the instance that could be read has {Describe(documents)}." : "."),
            };
        }

        // The blank "Project1" a fresh Project opens with is nobody's schedule: never saved and never touched.
        var real = documents.Where(d => !(d.Kind == "unsaved" && d.Saved == true)).ToList();
        if (real.Count == 0)
        {
            return new ActiveSchedule
            {
                Candidates = documents,
                Problem = (reason is not null && projectInstances == 0 ? reason + " " : "")
                          + "No schedule is open in Microsoft Project"
                          + (documents.Count > 0 ? " (only the blank one Project starts with)" : "")
                          + ". Ask the user to open it in Project, or pass the schedule's path.",
            };
        }

        if (real.Count > 1)
        {
            var active = real.FirstOrDefault(d => d.Active);
            return new ActiveSchedule
            {
                Candidates = documents,
                Problem = $"{real.Count} schedules are open in Microsoft Project: {Describe(real)}. "
                          + "Ask which one and pass its path."
                          + (active is { Kind: "file" }
                              ? $" If the user means the one in front, pass path '{active.FullName}'."
                              : active is not null
                                  ? $" The one in front, '{active.Name}', has no file yet: it must be saved in Project first."
                                  : ""),
            };
        }

        var only = real[0];
        if (only.Kind == "unsaved")
        {
            return new ActiveSchedule
            {
                Candidates = documents,
                Problem = $"The schedule open in Microsoft Project, '{only.Name}', has never been saved, so there is no "
                          + "file to read. Save it in Project (File > Save As) and try again, or pass a path.",
            };
        }

        if (only.Kind == "cloud")
        {
            return new ActiveSchedule
            {
                Candidates = documents,
                Problem = $"The schedule open in Microsoft Project, '{only.Name}', lives in Project Online, Project Server "
                          + $"or a web location ({only.FullName}), not in a local file. Save a copy as .mpp on this PC "
                          + "and pass its path.",
            };
        }

        return new ActiveSchedule
        {
            Path = only.FullName,
            Name = only.Name,
            Saved = only.Saved,
            Subprojects = only.Subprojects,
            Candidates = documents,
        };

        static string Describe(IReadOnlyList<OpenProjectDocument> docs) => string.Join("; ", docs.Select(d =>
            $"'{d.Name}' ({(d.Kind == "file" ? d.FullName : d.Kind == "unsaved" ? "never saved" : "in the cloud")}"
            + (d.Active ? ", in front" : "")
            + (d.Saved == false && d.Kind != "unsaved" ? ", unsaved changes" : "")
            + (d.Subprojects > 0 ? $", master with {d.Subprojects} subprojects" : "")
            + ")"));
    }

    /// <summary>
    /// Test seam, honoured only with automation switched off: the suites describe what Project would have
    /// open, as JSON {"instances": n, "documents": [{"name", "fullName", "saved", "active", "subprojects"}]},
    /// because a test must never attach to a Project a person is using.
    /// </summary>
    private static (IReadOnlyList<OpenProjectDocument>? Documents, IReadOnlyList<int> Pids, string? Reason)? TestOpenDocuments()
    {
        _testInstances = null;
        var json = Environment.GetEnvironmentVariable(TestOpenDocumentsVariable);
        if (string.IsNullOrWhiteSpace(json))
        {
            return null;
        }

        try
        {
            using var parsed = JsonDocument.Parse(json);
            var root = parsed.RootElement;
            var instances = root.TryGetProperty("instances", out var n) ? n.GetInt32() : 1;
            var documents = new List<OpenProjectDocument>();
            if (root.TryGetProperty("documents", out var list))
            {
                foreach (var d in list.EnumerateArray())
                {
                    string? Text(string name) =>
                        d.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;
                    var fullName = Text("fullName");
                    documents.Add(new OpenProjectDocument
                    {
                        Name = Text("name"),
                        FullName = fullName,
                        Saved = !d.TryGetProperty("saved", out var s) || s.GetBoolean(),
                        Active = d.TryGetProperty("active", out var a) && a.GetBoolean(),
                        Kind = OpenProjectDocument.KindOf(fullName),
                        Subprojects = d.TryGetProperty("subprojects", out var sp) ? sp.GetInt32() : 0,
                    });
                }
            }

            _testInstances = instances;
            var pids = Enumerable.Range(1, instances).ToList();
            return instances == 0
                ? (Array.Empty<OpenProjectDocument>(), pids, "Microsoft Project is not running.")
                : (documents, pids, null);
        }
        catch (Exception ex) when (ex is JsonException or InvalidOperationException or FormatException)
        {
            return (null, Array.Empty<int>(), $"{TestOpenDocumentsVariable} is not valid: {ex.Message}");
        }
    }
}
