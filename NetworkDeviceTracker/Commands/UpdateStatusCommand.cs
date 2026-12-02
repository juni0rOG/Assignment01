using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;
using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.Commands;

/// <summary>
/// Menu option 2: changes the status of an existing device, found by its 8-digit ID. The change is
/// written back to the existing record in devices.txt.
/// </summary>
public sealed class UpdateStatusCommand : MenuCommand
{
    private const string CancelledMessage = "The update was cancelled. Nothing was changed.";

    /// <summary>Creates the command.</summary>
    public UpdateStatusCommand(DeviceManager manager, ConsoleUI ui)
        : base(manager, ui)
    {
    }

    /// <inheritdoc />
    public override string Title => "Update a device's status";

    /// <inheritdoc />
    public override void Execute()
    {
        Ui.WriteHeading(Title);

        string id = Ui.ReadLine("Enter the 8-digit device ID (leave blank to cancel): ");
        if (id.Length == 0)
        {
            Ui.WriteWarning(CancelledMessage);
            return;
        }

        if (!InputValidator.IsValidDeviceId(id))
        {
            Ui.WriteError($"{InputValidator.DeviceIdFormatMessage}, e.g. 12345678. Returning to the menu.");
            return;
        }

        Device? device = Manager.FindById(id);
        WarnAboutSkippedRecords();
        if (device is null)
        {
            Ui.WriteWarning($"Device {id} was not found. Returning to the menu.");
            return;
        }

        Ui.WriteLine($"Device found: {device}");
        DeviceStatus? newStatus = PromptForStatus();
        if (newStatus is null)
        {
            Ui.WriteWarning(CancelledMessage);
            return;
        }

        OperationResult result = Manager.UpdateDeviceStatus(id, newStatus.Value);
        if (result.Success)
        {
            Ui.WriteSuccess(result.Message);
        }
        else
        {
            Ui.WriteWarning(result.Message);
        }
    }

    /// <summary>
    /// Asks for a status number (1-3) until a valid one is entered; returns null if the user cancels.
    /// </summary>
    private DeviceStatus? PromptForStatus()
    {
        Ui.WriteLine("New status:  1 = online   2 = offline   3 = maintenance");
        while (true)
        {
            string input = Ui.ReadLine("Enter 1, 2 or 3 (leave blank to cancel): ");
            if (input.Length == 0)
            {
                return null;
            }

            if (InputValidator.TryParseStatusChoice(input, out DeviceStatus status))
            {
                return status;
            }

            Ui.WriteError($"'{input}' is not a valid choice. Please enter 1, 2 or 3.");
        }
    }
}
