using System.Text;
using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.UI;

/// <summary>
/// All reading from and writing to the console goes through this class, so the rest of the program
/// never calls Console directly. Messages carry a text prefix ([OK], [!], [X]) as well as a colour,
/// so they are still clear without colour (for example in a saved transcript).
/// Console.Clear, Console.ReadKey and the window size are deliberately not used, because they fail
/// when input or output is redirected for automated testing.
/// </summary>
public sealed class ConsoleUI
{
    // Column widths of the device table.
    private const int IdWidth = InputValidator.DeviceIdLength;
    private const int NameWidth = InputValidator.MaxDeviceNameLength;
    private const int IpWidth = 15;      // the longest IPv4 address, "255.255.255.255"
    private const int StatusWidth = 11;  // the longest status, "maintenance"
    private const int ColumnGap = 2;
    private const int RuleWidth = IdWidth + NameWidth + IpWidth + StatusWidth + (3 * ColumnGap);
    private const int MinHeadingUnderline = 20;

    /// <summary>
    /// Prepares the console. When input is redirected from a file (automated tests), it is read as
    /// UTF-8 with byte-order-mark detection, because .NET does not remove a byte order mark from
    /// redirected input and it would otherwise corrupt the first answer (see BUG-05).
    /// </summary>
    public ConsoleUI()
    {
        if (Console.IsInputRedirected)
        {
            var reader = new StreamReader(
                Console.OpenStandardInput(), new UTF8Encoding(false), detectEncodingFromByteOrderMarks: true);
            Console.SetIn(reader);
        }
    }

    /// <summary>Writes a line of text (or an empty line).</summary>
    public void WriteLine(string text = "")
    {
        Console.WriteLine(text);
    }

    /// <summary>Writes a section heading underlined with '='.</summary>
    public void WriteHeading(string title)
    {
        Console.WriteLine();
        WriteInColour(title.ToUpperInvariant(), ConsoleColor.Cyan);
        Console.WriteLine(new string('=', Math.Max(title.Length, MinHeadingUnderline)));
    }

    /// <summary>Writes a horizontal rule the width of the device table.</summary>
    public void WriteRule(char character = '-')
    {
        Console.WriteLine(new string(character, RuleWidth));
    }

    /// <summary>Writes a success message in green.</summary>
    public void WriteSuccess(string message)
    {
        WriteInColour("[OK] " + message, ConsoleColor.Green);
    }

    /// <summary>Writes a warning or "nothing happened" message in yellow.</summary>
    public void WriteWarning(string message)
    {
        WriteInColour("[!] " + message, ConsoleColor.Yellow);
    }

    /// <summary>Writes an error message in red.</summary>
    public void WriteError(string message)
    {
        WriteInColour("[X] " + message, ConsoleColor.Red);
    }

    /// <summary>
    /// Shows a prompt and returns what the user typed, with surrounding spaces removed.
    /// When input comes from a file (automated tests) the input is echoed so the saved transcript
    /// shows what was "typed".
    /// </summary>
    /// <exception cref="InputClosedException">There is no more input to read.</exception>
    public string ReadLine(string prompt)
    {
        Console.Write(prompt);
        string? input = Console.ReadLine();

        if (input is null)
        {
            throw new InputClosedException("The input stream has ended.");
        }

        if (Console.IsInputRedirected)
        {
            Console.WriteLine(input);
        }

        return input.Trim();
    }

    /// <summary>
    /// Writes devices as an aligned table (ID, Name, IP address, Status), colouring each status.
    /// </summary>
    public void WriteDeviceTable(IReadOnlyList<Device> devices)
    {
        string gap = new string(' ', ColumnGap);

        // Negative alignment values pad each column on the right so the columns line up.
        Console.WriteLine($"{"ID",-IdWidth}{gap}{"Name",-NameWidth}{gap}{"IP Address",-IpWidth}{gap}Status");
        WriteRule();

        foreach (Device device in devices)
        {
            Console.Write($"{device.Id,-IdWidth}{gap}{device.Name,-NameWidth}{gap}{device.IpAddress,-IpWidth}{gap}");
            WriteInColour(device.Status.ToDisplayText(), GetStatusColour(device.Status));
        }

        WriteRule();
    }

    private static ConsoleColor GetStatusColour(DeviceStatus status)
    {
        switch (status)
        {
            case DeviceStatus.Online:
                return ConsoleColor.Green;
            case DeviceStatus.Offline:
                return ConsoleColor.Red;
            default:
                return ConsoleColor.Yellow;
        }
    }

    private static void WriteInColour(string text, ConsoleColor colour)
    {
        try
        {
            Console.ForegroundColor = colour;
            Console.WriteLine(text);
        }
        finally
        {
            // Always restore the normal colour, even if writing fails.
            Console.ResetColor();
        }
    }
}
