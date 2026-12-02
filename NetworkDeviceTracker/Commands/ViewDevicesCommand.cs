using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;

namespace NetworkDeviceTracker.Commands;

/// <summary>
/// Menu option 3: reads every record from devices.txt and shows a formatted table (ID, name,
/// IP address, status) followed by a status summary with counts and percentages.
/// </summary>
public sealed class ViewDevicesCommand : MenuCommand
{
    /// <summary>Creates the command.</summary>
    public ViewDevicesCommand(DeviceManager manager, ConsoleUI ui)
        : base(manager, ui)
    {
    }

    /// <inheritdoc />
    public override string Title => "View all devices";

    /// <inheritdoc />
    public override void Execute()
    {
        Ui.WriteHeading(Title);

        IReadOnlyList<Device> devices = Manager.GetAllDevices();
        WarnAboutSkippedRecords();

        if (devices.Count == 0)
        {
            Ui.WriteLine("No devices recorded yet. Choose option 1 to add one.");
            return;
        }

        Ui.WriteDeviceTable(devices);
        Ui.WriteLine(new StatusSummary(devices).ToDisplayText());
    }
}
