using System.Globalization;

namespace NetworkDeviceTracker.Persistence;

/// <summary>
/// Keeps a permanent, time-stamped history of every change (devices added and status updates)
/// in activity_log.txt. New entries are always appended, never overwritten.
/// </summary>
public sealed class ActivityLog
{
    /// <summary>The date and time format used in every log entry (and in devices_rejected.txt).</summary>
    public const string TimestampFormat = "yyyy-MM-dd HH:mm:ss";

    /// <summary>The action name recorded when a device is added.</summary>
    public const string AddAction = "ADD";

    /// <summary>The action name recorded when a device's status is changed.</summary>
    public const string UpdateAction = "UPDATE";

    // Width of the action column: the length of the longest action name ("UPDATE"), so the
    // columns of the log line up.
    private const int ActionColumnWidth = 6;

    private readonly string _filePath;

    /// <summary>Creates an activity log that writes to the given file.</summary>
    public ActivityLog(string filePath)
    {
        if (string.IsNullOrWhiteSpace(filePath))
        {
            throw new ArgumentException("A file path is required.", nameof(filePath));
        }

        _filePath = Path.GetFullPath(filePath);
    }

    /// <summary>
    /// Appends one entry such as "2026-12-02 14:05:33 | UPDATE | 12345678 | online -> maintenance".
    /// A logging failure must never stop the main operation, so errors are reported through the
    /// return value instead of an exception.
    /// </summary>
    /// <param name="action">A short action name, e.g. <see cref="AddAction"/> or <see cref="UpdateAction"/>.</param>
    /// <param name="deviceId">The device the action applies to.</param>
    /// <param name="details">A description of what changed.</param>
    /// <returns>True if the entry was written.</returns>
    public bool Record(string action, string deviceId, string details)
    {
        string timestamp = DateTime.Now.ToString(TimestampFormat, CultureInfo.InvariantCulture);
        string entry = $"{timestamp} | {action.PadRight(ActionColumnWidth)} | {deviceId} | {details}";

        try
        {
            string? directory = Path.GetDirectoryName(_filePath);
            if (!string.IsNullOrEmpty(directory))
            {
                Directory.CreateDirectory(directory);
            }

            File.AppendAllText(_filePath, entry + Environment.NewLine);
            return true;
        }
        catch (IOException)
        {
            return false;
        }
        catch (UnauthorizedAccessException)
        {
            return false;
        }
    }

    /// <summary>
    /// Returns the most recent log entries, oldest first.
    /// </summary>
    /// <param name="count">The maximum number of entries to return.</param>
    /// <exception cref="DataStoreException">The log file exists but cannot be read.</exception>
    public IReadOnlyList<string> ReadRecent(int count)
    {
        if (!File.Exists(_filePath) || count <= 0)
        {
            return new List<string>();
        }

        try
        {
            string[] lines = File.ReadAllLines(_filePath);
            int start = Math.Max(0, lines.Length - count);
            var recent = new List<string>();
            for (int i = start; i < lines.Length; i++)
            {
                if (!string.IsNullOrWhiteSpace(lines[i]))
                {
                    recent.Add(lines[i]);
                }
            }

            return recent;
        }
        catch (IOException ex)
        {
            throw new DataStoreException($"Could not read the activity log '{_filePath}': {ex.Message}", ex);
        }
        catch (UnauthorizedAccessException ex)
        {
            throw new DataStoreException($"Access to the activity log '{_filePath}' was denied.", ex);
        }
    }
}
