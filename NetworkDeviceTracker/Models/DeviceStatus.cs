namespace NetworkDeviceTracker.Models;

/// <summary>
/// The operational states a network device can be in.
/// </summary>
public enum DeviceStatus
{
    /// <summary>The device is running and reachable (the default for new devices).</summary>
    Online,

    /// <summary>The device is switched off or unreachable.</summary>
    Offline,

    /// <summary>The device is temporarily out of service for maintenance work.</summary>
    Maintenance
}

/// <summary>
/// Converts <see cref="DeviceStatus"/> values to and from the lower-case text that is shown to the
/// user and stored in devices.txt. Keeping the mapping in one place means the file format and the
/// screen output can never disagree.
/// </summary>
public static class DeviceStatusExtensions
{
    /// <summary>Returns the lower-case text for a status, e.g. "online".</summary>
    public static string ToDisplayText(this DeviceStatus status)
    {
        switch (status)
        {
            case DeviceStatus.Online:
                return "online";
            case DeviceStatus.Offline:
                return "offline";
            case DeviceStatus.Maintenance:
                return "maintenance";
            default:
                throw new ArgumentOutOfRangeException(nameof(status), status, "Unknown device status.");
        }
    }

    /// <summary>
    /// Converts stored status text (any letter case) back to a <see cref="DeviceStatus"/>.
    /// Enum.TryParse is deliberately not used: it would also accept numbers such as "7" and
    /// comma-separated combinations, which are not valid statuses.
    /// </summary>
    /// <returns>True if the text is one of the three known statuses.</returns>
    public static bool TryParseStoredText(string? text, out DeviceStatus status)
    {
        switch (text?.Trim().ToLowerInvariant())
        {
            case "online":
                status = DeviceStatus.Online;
                return true;
            case "offline":
                status = DeviceStatus.Offline;
                return true;
            case "maintenance":
                status = DeviceStatus.Maintenance;
                return true;
            default:
                status = DeviceStatus.Online;
                return false;
        }
    }
}
