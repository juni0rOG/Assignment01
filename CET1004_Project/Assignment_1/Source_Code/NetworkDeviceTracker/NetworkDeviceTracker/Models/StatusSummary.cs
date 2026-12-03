using System.Globalization;

namespace NetworkDeviceTracker.Models;

/// <summary>
/// Calculates how many devices are in each status and what percentage of the total that is.
/// Shown underneath the device list.
/// </summary>
public sealed class StatusSummary
{
    // One counter per status, looked up by the status value.
    private readonly Dictionary<DeviceStatus, int> _counts = new Dictionary<DeviceStatus, int>();

    /// <summary>
    /// Counts the devices in each status.
    /// </summary>
    /// <param name="devices">The devices to summarise.</param>
    public StatusSummary(IEnumerable<Device> devices)
    {
        foreach (DeviceStatus status in Enum.GetValues<DeviceStatus>())
        {
            _counts[status] = 0;
        }

        int total = 0;
        foreach (Device device in devices)
        {
            _counts[device.Status]++;
            total++;
        }

        Total = total;
    }

    /// <summary>The total number of devices.</summary>
    public int Total { get; }

    /// <summary>Returns the number of devices with the given status.</summary>
    public int GetCount(DeviceStatus status)
    {
        return _counts[status];
    }

    /// <summary>
    /// Returns the percentage of devices with the given status (0 when there are no devices,
    /// to avoid dividing by zero).
    /// </summary>
    public double GetPercentage(DeviceStatus status)
    {
        if (Total == 0)
        {
            return 0.0;
        }

        // 100.0 forces floating-point division; with integers 1 / 3 * 100 would give 0.
        return GetCount(status) * 100.0 / Total;
    }

    /// <summary>
    /// Returns a one-line summary, e.g. "Total: 4 | online: 3 (75.0%) | offline: 1 (25.0%) | maintenance: 0 (0.0%)".
    /// Invariant culture is used so the decimal point is always a dot.
    /// </summary>
    public string ToDisplayText()
    {
        var parts = new List<string> { $"Total: {Total}" };
        foreach (DeviceStatus status in Enum.GetValues<DeviceStatus>())
        {
            string percentage = GetPercentage(status).ToString("F1", CultureInfo.InvariantCulture);
            parts.Add($"{status.ToDisplayText()}: {GetCount(status)} ({percentage}%)");
        }

        return string.Join(" | ", parts);
    }
}
