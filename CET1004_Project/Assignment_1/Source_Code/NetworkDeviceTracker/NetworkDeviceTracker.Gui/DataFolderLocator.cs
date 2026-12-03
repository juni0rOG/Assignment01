namespace NetworkDeviceTracker.Gui;

/// <summary>
/// Finds the folder that holds devices.txt for the graphical window. It uses the same Data folder
/// as the console application, so both programs always show the same devices.
/// </summary>
public static class DataFolderLocator
{
    private const string ConsoleProjectFolder = "NetworkDeviceTracker";
    private const string ConsoleProjectFile = "NetworkDeviceTracker.csproj";

    /// <summary>
    /// Returns the data folder:
    /// 1. the folder given with --data-dir, if any;
    /// 2. otherwise the console project's Data folder, found by searching upwards from this
    ///    program's folder (it is a sibling project in the same solution);
    /// 3. otherwise a Data folder next to this program.
    /// </summary>
    /// <param name="requestedFolder">The folder given with --data-dir, or null.</param>
    public static string Resolve(string? requestedFolder)
    {
        if (!string.IsNullOrWhiteSpace(requestedFolder))
        {
            return Path.GetFullPath(requestedFolder);
        }

        DirectoryInfo? folder = new DirectoryInfo(AppContext.BaseDirectory);
        while (folder is not null)
        {
            if (File.Exists(Path.Combine(folder.FullName, ConsoleProjectFile)))
            {
                return Path.Combine(folder.FullName, NetworkDeviceTracker.Program.DataFolderName);
            }

            string siblingProject = Path.Combine(folder.FullName, ConsoleProjectFolder, ConsoleProjectFile);
            if (File.Exists(siblingProject))
            {
                return Path.Combine(folder.FullName, ConsoleProjectFolder, NetworkDeviceTracker.Program.DataFolderName);
            }

            folder = folder.Parent;
        }

        return Path.Combine(AppContext.BaseDirectory, NetworkDeviceTracker.Program.DataFolderName);
    }
}
