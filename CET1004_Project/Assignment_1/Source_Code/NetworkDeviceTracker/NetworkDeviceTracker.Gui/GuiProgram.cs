using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Services;

namespace NetworkDeviceTracker.Gui;

/// <summary>
/// Entry point of the graphical window. It creates the same objects as the console program
/// (repository, activity log, ID generator and DeviceManager) and shows them in a window.
/// </summary>
public static class GuiProgram
{
    private const string DataDirectoryOption = "--data-dir";
    private const string ScreenshotOption = "--screenshot";

    /// <summary>
    /// Starts the window.
    /// </summary>
    /// <param name="args">
    /// Optional: --data-dir &lt;folder&gt; to use another data folder, and --screenshot &lt;file.png&gt;
    /// to save a picture of the window and close (used to check the layout automatically).
    /// </param>
    /// <returns>0 when the window closes normally, 1 if it could not start.</returns>
    [STAThread]
    public static int Main(string[] args)
    {
        ApplicationConfiguration.Initialize();

        string? requestedFolder = null;
        string? screenshotPath = null;
        for (int i = 0; i < args.Length; i += 2)
        {
            bool hasValue = i + 1 < args.Length && !string.IsNullOrWhiteSpace(args[i + 1]);
            if (args[i] == DataDirectoryOption && hasValue)
            {
                requestedFolder = args[i + 1];
            }
            else if (args[i] == ScreenshotOption && hasValue)
            {
                screenshotPath = Path.GetFullPath(args[i + 1]);
            }
            else
            {
                MessageBox.Show($"Unknown or incomplete option '{args[i]}'.\nOptions: {DataDirectoryOption} <folder>, " +
                    $"{ScreenshotOption} <file.png>", "Network Device Tracker", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
        }

        try
        {
            string dataDirectory = DataFolderLocator.Resolve(requestedFolder);
            var repository = new TextFileDeviceRepository(
                Path.Combine(dataDirectory, NetworkDeviceTracker.Program.DevicesFileName));
            var activityLog = new ActivityLog(Path.Combine(dataDirectory, NetworkDeviceTracker.Program.ActivityLogFileName));
            var manager = new DeviceManager(repository, new DeviceIdGenerator(new Random()), activityLog);

            using var form = new MainForm(manager, dataDirectory, screenshotPath);
            Application.Run(form);
            return 0;
        }
        catch (Exception ex)
        {
            MessageBox.Show($"The application could not start: {ex.Message}", "Network Device Tracker",
                MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
