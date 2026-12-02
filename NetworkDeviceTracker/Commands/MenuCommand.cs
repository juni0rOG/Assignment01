using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;

namespace NetworkDeviceTracker.Commands;

/// <summary>
/// The base class for every main-menu option. Each option is a subclass that provides its own
/// <see cref="Title"/> and <see cref="Execute"/>. The main menu holds an array of MenuCommand
/// objects and calls Execute() without needing to know which option it is (polymorphism), so a new
/// option can be added by writing one new subclass.
/// </summary>
public abstract class MenuCommand
{
    /// <summary>
    /// Stores the objects every command needs.
    /// </summary>
    /// <param name="manager">The business logic used to read and change devices.</param>
    /// <param name="ui">The console user interface.</param>
    protected MenuCommand(DeviceManager manager, ConsoleUI ui)
    {
        Manager = manager ?? throw new ArgumentNullException(nameof(manager));
        Ui = ui ?? throw new ArgumentNullException(nameof(ui));
    }

    /// <summary>The text shown for this option in the main menu.</summary>
    public abstract string Title { get; }

    /// <summary>The business logic, available to every subclass.</summary>
    protected DeviceManager Manager { get; }

    /// <summary>The console user interface, available to every subclass.</summary>
    protected ConsoleUI Ui { get; }

    /// <summary>Runs this menu option.</summary>
    public abstract void Execute();

    /// <summary>
    /// Shared helper: warns the user if the last read of devices.txt had to skip unreadable lines.
    /// </summary>
    protected void WarnAboutSkippedRecords()
    {
        int skipped = Manager.LastSkippedRecordCount;
        if (skipped > 0)
        {
            Ui.WriteWarning($"{skipped} line(s) in devices.txt could not be read and were ignored. " +
                "They will be moved to devices_rejected.txt the next time the file is saved.");
        }
    }
}
