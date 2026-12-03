namespace NetworkDeviceTracker.Tests.TestDoubles;

/// <summary>
/// Creates a unique, empty folder for one test and deletes it afterwards, so tests that use real
/// files never share data and can safely run in parallel.
/// </summary>
public sealed class TempDirectory : IDisposable
{
    public TempDirectory()
    {
        DirectoryPath = Path.Combine(Path.GetTempPath(), "NetworkDeviceTracker.Tests", Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(DirectoryPath);
    }

    /// <summary>The full path of the temporary folder.</summary>
    public string DirectoryPath { get; }

    /// <summary>Returns the full path of a file inside the temporary folder.</summary>
    public string PathOf(string fileName)
    {
        return Path.Combine(DirectoryPath, fileName);
    }

    public void Dispose()
    {
        try
        {
            // Read-only files (used by the error-handling tests) must be made writable before deleting.
            foreach (string file in Directory.GetFiles(DirectoryPath, "*", SearchOption.AllDirectories))
            {
                File.SetAttributes(file, FileAttributes.Normal);
            }

            Directory.Delete(DirectoryPath, recursive: true);
        }
        catch (IOException)
        {
            // Clean-up is best effort; a leftover temp folder must not fail a test.
        }
        catch (UnauthorizedAccessException)
        {
        }
    }
}
