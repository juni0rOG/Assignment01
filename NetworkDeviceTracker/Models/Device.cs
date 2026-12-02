using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.Models;

/// <summary>
/// A single network device tracked by the application (for example a router or switch).
/// The ID, name and IP address cannot change after creation; only the status can change, and only
/// through <see cref="ChangeStatus"/>.
/// </summary>
public sealed class Device
{
    /// <summary>The character that separates the fields of a record in devices.txt.</summary>
    public const char FieldSeparator = '|';

    private const int FieldCount = 4;

    /// <summary>
    /// Creates a device after checking that every value is valid.
    /// </summary>
    /// <param name="id">The unique 8-digit device ID.</param>
    /// <param name="name">The device name, e.g. "Router-01".</param>
    /// <param name="ipAddress">The device's IPv4 address.</param>
    /// <param name="status">The starting status; new devices are online by default.</param>
    /// <exception cref="ArgumentException">Thrown when the ID or name is invalid.</exception>
    public Device(string id, string name, Ipv4Address ipAddress, DeviceStatus status = DeviceStatus.Online)
    {
        if (!InputValidator.IsValidDeviceId(id))
        {
            throw new ArgumentException(InputValidator.DeviceIdFormatMessage + ".", nameof(id));
        }

        if (!InputValidator.IsValidDeviceName(name, out string nameError))
        {
            throw new ArgumentException(nameError, nameof(name));
        }

        Id = id;
        Name = name.Trim();
        IpAddress = ipAddress ?? throw new ArgumentNullException(nameof(ipAddress));
        Status = status;
    }

    /// <summary>
    /// The unique 8-digit identifier. It is stored as text because it is a label, not a number used
    /// in calculations, and it is always compared exactly as written.
    /// </summary>
    public string Id { get; }

    /// <summary>The descriptive device name.</summary>
    public string Name { get; }

    /// <summary>The device's IPv4 address (unique across all devices).</summary>
    public Ipv4Address IpAddress { get; }

    /// <summary>The current status. It can only be changed through <see cref="ChangeStatus"/>.</summary>
    public DeviceStatus Status { get; private set; }

    /// <summary>
    /// Changes the device's status.
    /// </summary>
    /// <param name="newStatus">The status to change to.</param>
    /// <returns>True if the status changed; false if the device already had that status.</returns>
    public bool ChangeStatus(DeviceStatus newStatus)
    {
        if (newStatus == Status)
        {
            return false;
        }

        Status = newStatus;
        return true;
    }

    /// <summary>
    /// Converts the device to one line of devices.txt in the format ID|Name|IP|status.
    /// </summary>
    public string ToFileRecord()
    {
        return string.Join(FieldSeparator, Id, Name, IpAddress.ToString(), Status.ToDisplayText());
    }

    /// <summary>
    /// Converts one line of devices.txt back into a <see cref="Device"/>.
    /// </summary>
    /// <param name="line">A line in the format ID|Name|IP|status.</param>
    /// <param name="device">The device, or null if the line is not a valid record.</param>
    /// <returns>True if the line was a valid record.</returns>
    public static bool TryParseRecord(string? line, out Device? device)
    {
        device = null;
        if (string.IsNullOrWhiteSpace(line))
        {
            return false;
        }

        string[] fields = line.Split(FieldSeparator);
        if (fields.Length != FieldCount)
        {
            return false;
        }

        string id = fields[0].Trim();
        string name = fields[1].Trim();

        if (!InputValidator.IsValidDeviceId(id) || !InputValidator.IsValidDeviceName(name, out _))
        {
            return false;
        }

        if (!Ipv4Address.TryParse(fields[2], out Ipv4Address? ipAddress, out _) || ipAddress is null)
        {
            return false;
        }

        if (!DeviceStatusExtensions.TryParseStoredText(fields[3], out DeviceStatus status))
        {
            return false;
        }

        device = new Device(id, name, ipAddress, status);
        return true;
    }

    /// <summary>Returns a one-line description, e.g. "12345678 Router-01 (192.168.1.1) - online".</summary>
    public override string ToString()
    {
        return $"{Id} {Name} ({IpAddress}) - {Status.ToDisplayText()}";
    }
}
