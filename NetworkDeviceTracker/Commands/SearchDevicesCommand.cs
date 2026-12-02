using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;

namespace NetworkDeviceTracker.Commands;

/// <summary>
/// Menu option 4 (extra feature): finds devices whose name or IP address contains the text entered.
/// </summary>
public sealed class SearchDevicesCommand : MenuCommand
{
    /// <summary>Creates the command.</summary>
    public SearchDevicesCommand(DeviceManager manager, ConsoleUI ui)
        : base(manager, ui)
    {
    }

    /// <inheritdoc />
    public override string Title => "Search devices (extra)";

    /// <inheritdoc />
    public override void Execute()
    {
        Ui.WriteHeading("Search devices");

        string term = Ui.ReadLine("Enter part of a device name or IP address: ");
        if (term.Length == 0)
        {
            Ui.WriteWarning("No search text was entered.");
            return;
        }

        IReadOnlyList<Device> matches = Manager.SearchDevices(term);
        WarnAboutSkippedRecords();

        if (matches.Count == 0)
        {
            Ui.WriteWarning($"No devices match '{term}'.");
            return;
        }

        Ui.WriteDeviceTable(matches);
        Ui.WriteLine($"{matches.Count} device(s) found.");
    }
}
