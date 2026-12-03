using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;

namespace NetworkDeviceTracker.Commands;

/// <summary>
/// Menu option 5 (extra feature): shows the most recent entries from activity_log.txt.
/// </summary>
public sealed class ViewActivityLogCommand : MenuCommand
{
    /// <summary>How many log entries are shown.</summary>
    public const int EntriesToShow = 15;

    /// <summary>Creates the command.</summary>
    public ViewActivityLogCommand(DeviceManager manager, ConsoleUI ui)
        : base(manager, ui)
    {
    }

    /// <inheritdoc />
    public override string Title => "View activity log (extra)";

    /// <inheritdoc />
    public override void Execute()
    {
        Ui.WriteHeading("Activity log");

        IReadOnlyList<string> entries = Manager.GetRecentActivity(EntriesToShow);
        if (entries.Count == 0)
        {
            Ui.WriteLine("The activity log is empty. Adding or updating a device creates an entry.");
            return;
        }

        foreach (string entry in entries)
        {
            Ui.WriteLine(entry);
        }

        Ui.WriteRule();
        Ui.WriteLine($"Showing the last {entries.Count} entr{(entries.Count == 1 ? "y" : "ies")}.");
    }
}
