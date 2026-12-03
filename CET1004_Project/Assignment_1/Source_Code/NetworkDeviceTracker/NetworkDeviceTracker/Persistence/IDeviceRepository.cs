using NetworkDeviceTracker.Models;

namespace NetworkDeviceTracker.Persistence;

/// <summary>
/// Stores and retrieves the full list of devices. The rest of the program depends only on this
/// interface, so the storage method (text file, in-memory list for testing, database in future)
/// can be swapped without changing the business logic.
/// </summary>
public interface IDeviceRepository
{
    /// <summary>
    /// The number of unreadable records (for example a damaged line) found by the most recent
    /// <see cref="LoadAll"/> that have not yet been moved out by a successful <see cref="SaveAll"/>.
    /// </summary>
    int LastSkippedLineCount { get; }

    /// <summary>Reads every stored device, in stored order.</summary>
    IReadOnlyList<Device> LoadAll();

    /// <summary>Replaces the stored devices with the given list, keeping the given order.</summary>
    void SaveAll(IEnumerable<Device> devices);
}
