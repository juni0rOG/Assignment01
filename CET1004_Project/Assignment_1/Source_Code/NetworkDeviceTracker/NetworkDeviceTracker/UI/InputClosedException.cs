namespace NetworkDeviceTracker.UI;

/// <summary>
/// Thrown when there is no more input to read (for example Ctrl+Z in the console, or the end of a
/// scripted test file). The main menu catches it and closes the application cleanly instead of
/// looping forever waiting for input that will never arrive.
/// </summary>
public sealed class InputClosedException : Exception
{
    /// <summary>Creates the exception with a message.</summary>
    public InputClosedException(string message)
        : base(message)
    {
    }
}
