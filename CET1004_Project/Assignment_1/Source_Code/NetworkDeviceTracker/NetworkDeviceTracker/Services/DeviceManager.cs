using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.Services;

/// <summary>
/// Applies the business rules of the device tracker: unique IDs, unique IP addresses, default
/// status, and updating an existing record in place. Every operation reloads the devices from the
/// repository first, so the data is always the latest version on disk.
/// </summary>
public sealed class DeviceManager
{
    private readonly IDeviceRepository _repository;
    private readonly DeviceIdGenerator _idGenerator;
    private readonly ActivityLog? _activityLog;

    /// <summary>
    /// Creates the manager.
    /// </summary>
    /// <param name="repository">Where devices are stored.</param>
    /// <param name="idGenerator">Generates new device IDs.</param>
    /// <param name="activityLog">Optional history log of changes.</param>
    public DeviceManager(IDeviceRepository repository, DeviceIdGenerator idGenerator, ActivityLog? activityLog = null)
    {
        _repository = repository ?? throw new ArgumentNullException(nameof(repository));
        _idGenerator = idGenerator ?? throw new ArgumentNullException(nameof(idGenerator));
        _activityLog = activityLog;
    }

    /// <summary>
    /// The number of unreadable stored records found by the most recent load that have not yet been
    /// moved out by a successful save.
    /// </summary>
    public int LastSkippedRecordCount => _repository.LastSkippedLineCount;

    /// <summary>
    /// Builds the message used whenever an IP address is already taken, so the wording is the same
    /// everywhere it is shown.
    /// </summary>
    public static string DescribeIpConflict(Ipv4Address address, Device owner)
    {
        return $"The IP address {address} is already used by device {owner.Id} ({owner.Name}).";
    }

    /// <summary>Generates a new 8-digit ID that no stored device is using.</summary>
    public string GenerateNewDeviceId()
    {
        var existingIds = new HashSet<string>();
        foreach (Device device in _repository.LoadAll())
        {
            existingIds.Add(device.Id);
        }

        return _idGenerator.GenerateUniqueId(existingIds);
    }

    /// <summary>
    /// Checks whether an IP address is already assigned to a stored device.
    /// </summary>
    /// <param name="address">The address to check.</param>
    /// <param name="owner">The device using the address, or null if it is free.</param>
    /// <returns>True if the address is already in use.</returns>
    public bool IsIpAddressInUse(Ipv4Address address, out Device? owner)
    {
        owner = FindByIpAddress(_repository.LoadAll(), address);
        return owner is not null;
    }

    /// <summary>
    /// Validates the details and, if they are valid and the IP address is unique, stores a new
    /// device with the default status "online" and records it in the activity log.
    /// </summary>
    /// <param name="id">The ID produced by <see cref="GenerateNewDeviceId"/>.</param>
    /// <param name="name">The device name.</param>
    /// <param name="ipText">The IP address as typed by the user.</param>
    /// <returns>A successful result containing the new device, or a failed result explaining why.</returns>
    /// <exception cref="DataStoreException">The devices file could not be read or written.</exception>
    public OperationResult AddDevice(string id, string name, string ipText)
    {
        if (!InputValidator.IsValidDeviceId(id))
        {
            return OperationResult.Fail(InputValidator.DeviceIdFormatMessage + ".");
        }

        if (!InputValidator.IsValidDeviceName(name, out string nameError))
        {
            return OperationResult.Fail(nameError);
        }

        if (!Ipv4Address.TryParse(ipText, out Ipv4Address? address, out string ipError) || address is null)
        {
            return OperationResult.Fail(ipError);
        }

        List<Device> devices = _repository.LoadAll().ToList();

        if (FindById(devices, id) is not null)
        {
            return OperationResult.Fail($"The ID {id} is already in use. Please try again.");
        }

        Device? owner = FindByIpAddress(devices, address);
        if (owner is not null)
        {
            return OperationResult.Fail(DescribeIpConflict(address, owner));
        }

        var device = new Device(id, name, address, DeviceStatus.Online);
        devices.Add(device);
        _repository.SaveAll(devices);

        string logWarning = LogChange(
            ActivityLog.AddAction, device.Id, $"{device.Name} {device.IpAddress} {device.Status.ToDisplayText()}");
        string message = $"Device {device.Id} '{device.Name}' ({device.IpAddress}) was added with status online.";
        return OperationResult.Ok(message + logWarning, device);
    }

    /// <summary>
    /// Changes the status of an existing device and writes the change back to devices.txt.
    /// The devices are saved in their original order, so the updated record stays on the same line;
    /// the file as a whole is rewritten in the standard format (header line, one record per line).
    /// </summary>
    /// <param name="id">The 8-digit ID of the device.</param>
    /// <param name="newStatus">The status to change to.</param>
    /// <returns>A successful result, or a failed result for a bad ID, unknown device or unchanged status.</returns>
    /// <exception cref="DataStoreException">The devices file could not be read or written.</exception>
    public OperationResult UpdateDeviceStatus(string id, DeviceStatus newStatus)
    {
        if (!InputValidator.IsValidDeviceId(id))
        {
            return OperationResult.Fail(InputValidator.DeviceIdFormatMessage + ".");
        }

        List<Device> devices = _repository.LoadAll().ToList();
        Device? device = FindById(devices, id);
        if (device is null)
        {
            return OperationResult.Fail($"Device {id} was not found.");
        }

        DeviceStatus oldStatus = device.Status;
        if (!device.ChangeStatus(newStatus))
        {
            return OperationResult.Fail(
                $"Device {id} is already {newStatus.ToDisplayText()}. No change was made.", device);
        }

        _repository.SaveAll(devices);

        string change = $"{oldStatus.ToDisplayText()} -> {newStatus.ToDisplayText()}";
        string logWarning = LogChange(ActivityLog.UpdateAction, device.Id, change);
        string message = $"Device {device.Id} ({device.Name}) status changed: {change}.";
        return OperationResult.Ok(message + logWarning, device);
    }

    /// <summary>Finds a stored device by its ID, or returns null if there is none.</summary>
    public Device? FindById(string id)
    {
        return FindById(_repository.LoadAll(), id);
    }

    /// <summary>
    /// Returns every stored device sorted by IP address in numeric order (so 10.0.0.2 comes before
    /// 10.0.0.10). Sorting is for display only; the file keeps its own order.
    /// </summary>
    public IReadOnlyList<Device> GetAllDevices()
    {
        return _repository.LoadAll()
            .OrderBy(device => device.IpAddress.ToUInt32())
            .ToList();
    }

    /// <summary>
    /// Returns the devices whose name or IP address contains the search text (ignoring letter case),
    /// sorted by IP address.
    /// </summary>
    public IReadOnlyList<Device> SearchDevices(string searchText)
    {
        string term = searchText?.Trim() ?? string.Empty;
        if (term.Length == 0)
        {
            return new List<Device>();
        }

        var matches = new List<Device>();
        foreach (Device device in GetAllDevices())
        {
            bool nameMatches = device.Name.Contains(term, StringComparison.OrdinalIgnoreCase);
            bool ipMatches = device.IpAddress.ToString().Contains(term, StringComparison.Ordinal);
            if (nameMatches || ipMatches)
            {
                matches.Add(device);
            }
        }

        return matches;
    }

    /// <summary>Returns the most recent activity log entries (oldest first).</summary>
    public IReadOnlyList<string> GetRecentActivity(int count)
    {
        return _activityLog?.ReadRecent(count) ?? new List<string>();
    }

    private static Device? FindById(IEnumerable<Device> devices, string id)
    {
        foreach (Device device in devices)
        {
            if (device.Id == id)
            {
                return device;
            }
        }

        return null;
    }

    private static Device? FindByIpAddress(IEnumerable<Device> devices, Ipv4Address address)
    {
        foreach (Device device in devices)
        {
            if (device.IpAddress.Equals(address))
            {
                return device;
            }
        }

        return null;
    }

    /// <summary>
    /// Writes an entry to the activity log. Returns an extra warning for the user if the log could
    /// not be written (the main change has already been saved, so it is not undone).
    /// </summary>
    private string LogChange(string action, string deviceId, string details)
    {
        if (_activityLog is null || _activityLog.Record(action, deviceId, details))
        {
            return string.Empty;
        }

        return " (Warning: the activity log could not be updated.)";
    }
}
