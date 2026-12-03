using System.Globalization;
using NetworkDeviceTracker.Models;

namespace NetworkDeviceTracker.Persistence;

/// <summary>
/// Stores devices in a plain text file (devices.txt), one device per line in the format
/// ID|Name|IPAddress|status. This is the only class that reads or writes devices.txt.
/// </summary>
public sealed class TextFileDeviceRepository : IDeviceRepository
{
    /// <summary>The first line written to the file, describing the format for anyone opening it.</summary>
    public const string HeaderLine = "# ID|Name|IPAddress|Status  (one device per line)";

    private readonly string _filePath;

    // Lines that could not be read by the last LoadAll, each described with a timestamp, its line
    // number and the reason. They wait here until the next successful save moves them to
    // devices_rejected.txt, so damaged data is never silently thrown away.
    private readonly List<string> _skippedLines = new List<string>();

    /// <summary>
    /// Creates a repository for the given file. The file does not need to exist yet.
    /// </summary>
    /// <param name="filePath">Full or relative path of devices.txt.</param>
    public TextFileDeviceRepository(string filePath)
    {
        if (string.IsNullOrWhiteSpace(filePath))
        {
            throw new ArgumentException("A file path is required.", nameof(filePath));
        }

        _filePath = Path.GetFullPath(filePath);
    }

    /// <summary>The backup copy of the previous version, written before every save.</summary>
    public string BackupPath => Path.ChangeExtension(_filePath, ".bak");

    /// <summary>Where unreadable lines are moved to when the file is next saved.</summary>
    public string RejectedLinesPath =>
        Path.Combine(
            Path.GetDirectoryName(_filePath) ?? string.Empty,
            Path.GetFileNameWithoutExtension(_filePath) + "_rejected.txt");

    /// <inheritdoc />
    public int LastSkippedLineCount => _skippedLines.Count;

    /// <summary>
    /// Reads every valid device from the file. A missing file is treated as an empty list.
    /// Blank lines and lines starting with '#' are ignored (they are not kept when the file is next
    /// saved, but the previous version remains in devices.bak). Invalid lines and lines that repeat
    /// an existing ID or IP address are skipped and counted in <see cref="LastSkippedLineCount"/>.
    /// </summary>
    /// <exception cref="DataStoreException">The file exists but cannot be read.</exception>
    public IReadOnlyList<Device> LoadAll()
    {
        _skippedLines.Clear();
        var devices = new List<Device>();

        if (!File.Exists(_filePath))
        {
            return devices;
        }

        string[] lines;
        try
        {
            // ReadAllLines detects and removes a UTF-8 byte order mark automatically.
            lines = File.ReadAllLines(_filePath);
        }
        catch (IOException ex)
        {
            throw new DataStoreException($"Could not read the devices file '{_filePath}': {ex.Message}", ex);
        }
        catch (UnauthorizedAccessException ex)
        {
            throw new DataStoreException($"Access to the devices file '{_filePath}' was denied.", ex);
        }

        // Sets give fast "have I seen this before?" checks while reading.
        var seenIds = new HashSet<string>();
        var seenAddresses = new HashSet<uint>();

        for (int index = 0; index < lines.Length; index++)
        {
            string line = lines[index];
            if (string.IsNullOrWhiteSpace(line) || line.TrimStart().StartsWith('#'))
            {
                continue;
            }

            if (!Device.TryParseRecord(line, out Device? device) || device is null)
            {
                _skippedLines.Add(DescribeSkippedLine(index, line, "invalid format"));
                continue;
            }

            if (seenIds.Contains(device.Id) || seenAddresses.Contains(device.IpAddress.ToUInt32()))
            {
                _skippedLines.Add(DescribeSkippedLine(index, line, "duplicate ID or IP address"));
                continue;
            }

            seenIds.Add(device.Id);
            seenAddresses.Add(device.IpAddress.ToUInt32());
            devices.Add(device);
        }

        return devices;
    }

    /// <summary>
    /// Writes all devices to the file, replacing its previous contents.
    /// The new content is written to a temporary file first and then moved over devices.txt, so a
    /// failure part-way through never leaves a half-written devices file. The previous version is
    /// copied to devices.bak, and any lines skipped by the last load are moved to devices_rejected.txt.
    /// </summary>
    /// <exception cref="DataStoreException">The file cannot be written.</exception>
    public void SaveAll(IEnumerable<Device> devices)
    {
        string tempPath = _filePath + ".tmp";
        try
        {
            string? directory = Path.GetDirectoryName(_filePath);
            if (!string.IsNullOrEmpty(directory))
            {
                Directory.CreateDirectory(directory);
            }

            var lines = new List<string> { HeaderLine };
            foreach (Device device in devices)
            {
                lines.Add(device.ToFileRecord());
            }

            File.WriteAllLines(tempPath, lines);

            // The rejected-lines file is opened BEFORE devices.txt is replaced: if it cannot be
            // opened (read-only or locked) the save stops here and devices.txt is left untouched.
            // The lines are only written AFTER the replacement succeeds, so a failed save never
            // copies them twice.
            using (StreamWriter? rejectedWriter = _skippedLines.Count > 0 ? File.AppendText(RejectedLinesPath) : null)
            {
                if (File.Exists(_filePath))
                {
                    CopyToBackup();
                }

                File.Move(tempPath, _filePath, overwrite: true);

                if (rejectedWriter is not null)
                {
                    foreach (string skippedLine in _skippedLines)
                    {
                        rejectedWriter.WriteLine(skippedLine);
                    }

                    _skippedLines.Clear();
                }
            }
        }
        catch (IOException ex)
        {
            throw new DataStoreException($"Could not save the devices file '{_filePath}': {ex.Message}", ex);
        }
        catch (UnauthorizedAccessException ex)
        {
            throw new DataStoreException(
                $"Could not save the devices file '{_filePath}' - it may be read-only or in use.", ex);
        }
        finally
        {
            DeleteQuietly(tempPath);
        }
    }

    /// <summary>
    /// Copies the current devices file to devices.bak. File.Copy also copies file attributes, so
    /// the backup is explicitly made writable before and after copying; otherwise a read-only
    /// devices.txt would leave a read-only backup that blocks every later save.
    /// </summary>
    private void CopyToBackup()
    {
        if (File.Exists(BackupPath))
        {
            File.SetAttributes(BackupPath, FileAttributes.Normal);
        }

        File.Copy(_filePath, BackupPath, overwrite: true);
        File.SetAttributes(BackupPath, FileAttributes.Normal);
    }

    private static string DescribeSkippedLine(int index, string line, string reason)
    {
        string timestamp = DateTime.Now.ToString(ActivityLog.TimestampFormat, CultureInfo.InvariantCulture);
        return $"{timestamp} | line {index + 1} | {reason} | {line}";
    }

    private static void DeleteQuietly(string path)
    {
        try
        {
            if (File.Exists(path))
            {
                File.Delete(path);
            }
        }
        catch (IOException)
        {
            // The temporary file is harmless if it cannot be removed; the next save overwrites it.
        }
        catch (UnauthorizedAccessException)
        {
            // Same reason as above: a leftover temporary file does no harm.
        }
    }
}
