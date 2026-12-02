using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;
using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.Commands;

/// <summary>
/// Menu option 1: adds a new device. A unique 8-digit ID is generated first, then the user is asked
/// for the name and IP address; the device is saved with the default status "online".
/// </summary>
public sealed class AddDeviceCommand : MenuCommand
{
    /// <summary>Creates the command.</summary>
    public AddDeviceCommand(DeviceManager manager, ConsoleUI ui)
        : base(manager, ui)
    {
    }

    /// <inheritdoc />
    public override string Title => "Add a new device";

    /// <inheritdoc />
    public override void Execute()
    {
        Ui.WriteHeading(Title);
        WarnAboutSkippedRecords();

        string id = Manager.GenerateNewDeviceId();
        Ui.WriteLine($"New device ID: {id}");

        string? name = PromptForName();
        if (name is null)
        {
            Ui.WriteWarning("Adding the device was cancelled. Nothing was saved.");
            return;
        }

        Ipv4Address? address = PromptForIpAddress();
        if (address is null)
        {
            Ui.WriteWarning("Adding the device was cancelled. Nothing was saved.");
            return;
        }

        OperationResult result = Manager.AddDevice(id, name, address.ToString());
        if (result.Success)
        {
            Ui.WriteSuccess(result.Message);
        }
        else
        {
            Ui.WriteError(result.Message);
        }
    }

    /// <summary>Asks for a device name until a valid one is entered; returns null if the user cancels.</summary>
    private string? PromptForName()
    {
        while (true)
        {
            string input = Ui.ReadLine("Enter the device name, e.g. Router-01 (leave blank to cancel): ");
            if (input.Length == 0)
            {
                return null;
            }

            if (InputValidator.IsValidDeviceName(input, out string error))
            {
                return input;
            }

            Ui.WriteError(error);
        }
    }

    /// <summary>
    /// Asks for an IP address until a valid, unused one is entered; returns null if the user cancels.
    /// </summary>
    private Ipv4Address? PromptForIpAddress()
    {
        while (true)
        {
            string input = Ui.ReadLine("Enter the IP address, e.g. 192.168.1.10 (leave blank to cancel): ");
            if (input.Length == 0)
            {
                return null;
            }

            if (!Ipv4Address.TryParse(input, out Ipv4Address? address, out string error) || address is null)
            {
                Ui.WriteError(error);
                continue;
            }

            if (Manager.IsIpAddressInUse(address, out Device? owner) && owner is not null)
            {
                Ui.WriteError($"The IP address {address} is already used by device {owner.Id} ({owner.Name}). " +
                    "Please enter a different address.");
                continue;
            }

            return address;
        }
    }
}
