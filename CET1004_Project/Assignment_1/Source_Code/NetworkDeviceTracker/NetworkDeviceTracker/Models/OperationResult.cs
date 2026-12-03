namespace NetworkDeviceTracker.Models;

/// <summary>
/// The outcome of a business operation such as adding a device or updating its status.
/// Expected outcomes (duplicate IP, device not found, no change) are returned as a failed result
/// with a message, rather than thrown as exceptions.
/// </summary>
public sealed class OperationResult
{
    private OperationResult(bool success, string message, Device? device)
    {
        Success = success;
        Message = message;
        Device = device;
    }

    /// <summary>True if the operation completed and changed the stored data.</summary>
    public bool Success { get; }

    /// <summary>A message describing the outcome, suitable for showing to the user.</summary>
    public string Message { get; }

    /// <summary>The device involved, if any.</summary>
    public Device? Device { get; }

    /// <summary>Creates a successful result.</summary>
    public static OperationResult Ok(string message, Device? device = null)
    {
        return new OperationResult(true, message, device);
    }

    /// <summary>Creates a failed result.</summary>
    public static OperationResult Fail(string message, Device? device = null)
    {
        return new OperationResult(false, message, device);
    }
}
