namespace NetworkDeviceTracker.Persistence;

/// <summary>
/// Thrown when a data file cannot be read or written (for example it is read-only, locked by
/// another program or the disk is full). It carries a message that can be shown to the user,
/// while the original system exception is kept as the inner exception.
/// </summary>
public sealed class DataStoreException : Exception
{
    /// <summary>Creates the exception with a user-friendly message.</summary>
    public DataStoreException(string message)
        : base(message)
    {
    }

    /// <summary>Creates the exception with a user-friendly message and the underlying cause.</summary>
    public DataStoreException(string message, Exception innerException)
        : base(message, innerException)
    {
    }
}
