using NetworkDeviceTracker.Commands;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.UI;

namespace NetworkDeviceTracker;

/// <summary>
/// The entry point. Works out where the data files are, creates the objects the application needs,
/// connects them together and starts the main menu.
/// </summary>
public static class Program
{
    /// <summary>The name of the folder that holds devices.txt and activity_log.txt.</summary>
    public const string DataFolderName = "Data";

    /// <summary>The name of the devices data file.</summary>
    public const string DevicesFileName = "devices.txt";

    /// <summary>The name of the activity log file.</summary>
    public const string ActivityLogFileName = "activity_log.txt";

    private const string ProjectFileName = "NetworkDeviceTracker.csproj";
    private const string DataDirectoryOption = "--data-dir";

    /// <summary>
    /// Starts the application.
    /// </summary>
    /// <param name="args">
    /// Optional: --data-dir &lt;folder&gt; to use a different data folder (used by the automated tests).
    /// </param>
    /// <returns>0 when the application closes normally, 1 if it could not start.</returns>
    public static int Main(string[] args)
    {
        var ui = new ConsoleUI();
        try
        {
            string dataDirectory = ResolveDataDirectory(args);

            var repository = new TextFileDeviceRepository(Path.Combine(dataDirectory, DevicesFileName));
            var activityLog = new ActivityLog(Path.Combine(dataDirectory, ActivityLogFileName));
            var manager = new DeviceManager(repository, new DeviceIdGenerator(new Random()), activityLog);

            // The order of this array is the order of the options in the main menu.
            MenuCommand[] commands =
            {
                new AddDeviceCommand(manager, ui),
                new UpdateStatusCommand(manager, ui),
                new ViewDevicesCommand(manager, ui),
                new SearchDevicesCommand(manager, ui),
                new ViewActivityLogCommand(manager, ui),
            };

            ui.WriteLine("Network Device Tracker");
            ui.WriteLine($"Data folder: {dataDirectory}");

            new MainMenu(ui, commands).Run();
            return 0;
        }
        catch (Exception ex)
        {
            ui.WriteError($"The application could not start: {ex.Message}");
            return 1;
        }
    }

    /// <summary>
    /// Decides which folder holds the data files:
    /// 1. the folder given after --data-dir, if present;
    /// 2. otherwise the Data folder of the project (found by searching upwards from the program's
    ///    folder for NetworkDeviceTracker.csproj), so the files are visible in Visual Studio;
    /// 3. otherwise a Data folder next to the program.
    /// </summary>
    /// <exception cref="ArgumentException">
    /// An unknown option is given, or --data-dir is given without a folder.
    /// </exception>
    public static string ResolveDataDirectory(string[] args)
    {
        string? requestedFolder = null;
        int index = 0;
        while (index < args.Length)
        {
            if (args[index] != DataDirectoryOption)
            {
                throw new ArgumentException(
                    $"Unknown option '{args[index]}'. The only option is {DataDirectoryOption} <folder>.");
            }

            if (index + 1 >= args.Length || string.IsNullOrWhiteSpace(args[index + 1]))
            {
                throw new ArgumentException($"{DataDirectoryOption} must be followed by a folder path.");
            }

            requestedFolder = args[index + 1];
            index += 2; // skip the option and its folder value
        }

        if (requestedFolder is not null)
        {
            return Path.GetFullPath(requestedFolder);
        }

        DirectoryInfo? folder = new DirectoryInfo(AppContext.BaseDirectory);
        while (folder is not null)
        {
            if (File.Exists(Path.Combine(folder.FullName, ProjectFileName)))
            {
                return Path.Combine(folder.FullName, DataFolderName);
            }

            folder = folder.Parent;
        }

        return Path.Combine(AppContext.BaseDirectory, DataFolderName);
    }
}
