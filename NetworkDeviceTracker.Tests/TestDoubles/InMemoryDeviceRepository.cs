using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Persistence;

namespace NetworkDeviceTracker.Tests.TestDoubles;

/// <summary>
/// A second implementation of <see cref="IDeviceRepository"/> that keeps records in memory, so
/// <see cref="Services.DeviceManager"/> can be unit-tested without touching the disk.
/// Records are stored as text (exactly like the file) and parsed on every load, so a change that
/// is not saved through <see cref="SaveAll"/> is lost, just as it would be with the real file.
/// </summary>
public sealed class InMemoryDeviceRepository : IDeviceRepository
{
    private List<string> _records = new List<string>();

    /// <summary>
    /// How many times <see cref="SaveAll"/> has been called (lets tests check that nothing was saved).
    /// </summary>
    public int SaveCount { get; private set; }

    /// <inheritdoc />
    public int LastSkippedLineCount => 0;

    /// <summary>The stored records, in stored order, as they would appear in devices.txt.</summary>
    public IReadOnlyList<string> Records => _records;

    /// <summary>Adds devices directly to the store (test set-up only).</summary>
    public void Seed(params Device[] devices)
    {
        foreach (Device device in devices)
        {
            _records.Add(device.ToFileRecord());
        }
    }

    /// <inheritdoc />
    public IReadOnlyList<Device> LoadAll()
    {
        var devices = new List<Device>();
        foreach (string record in _records)
        {
            if (Device.TryParseRecord(record, out Device? device) && device is not null)
            {
                devices.Add(device);
            }
        }

        return devices;
    }

    /// <inheritdoc />
    public void SaveAll(IEnumerable<Device> devices)
    {
        _records = devices.Select(device => device.ToFileRecord()).ToList();
        SaveCount++;
    }
}
