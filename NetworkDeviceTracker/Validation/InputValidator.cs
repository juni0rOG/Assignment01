using System.Globalization;
using NetworkDeviceTracker.Models;

namespace NetworkDeviceTracker.Validation;

/// <summary>
/// Reusable validation rules for everything the user types. IP addresses are validated by
/// <see cref="Ipv4Address.TryParse"/>.
/// </summary>
public static class InputValidator
{
    /// <summary>Every device ID has exactly this many digits.</summary>
    public const int DeviceIdLength = 8;

    /// <summary>The longest device name allowed (also the width of the Name column in the device table).</summary>
    public const int MaxDeviceNameLength = 30;

    /// <summary>The message shown when a device ID is not exactly 8 digits.</summary>
    public const string DeviceIdFormatMessage = "A device ID must be exactly 8 digits";

    // Menu numbers are short; limiting the length first means a very long number cannot overflow int.Parse.
    private const int MaxMenuInputLength = 3;

    /// <summary>
    /// Checks that an ID is exactly 8 ASCII digits (0-9).
    /// </summary>
    public static bool IsValidDeviceId(string? id)
    {
        if (id is null || id.Length != DeviceIdLength)
        {
            return false;
        }

        foreach (char character in id)
        {
            if (!char.IsAsciiDigit(character))
            {
                return false;
            }
        }

        return true;
    }

    /// <summary>
    /// Checks a device name: 1-30 characters (ignoring surrounding spaces) made of ASCII letters,
    /// digits, spaces, hyphens, underscores and dots. The '|' character is never allowed because
    /// it separates the fields in devices.txt.
    /// </summary>
    /// <param name="name">The name to check.</param>
    /// <param name="error">Why the name is invalid; empty when it is valid.</param>
    /// <returns>True if the name is valid.</returns>
    public static bool IsValidDeviceName(string? name, out string error)
    {
        string trimmed = name?.Trim() ?? string.Empty;

        if (trimmed.Length == 0)
        {
            error = "The device name cannot be empty.";
            return false;
        }

        if (trimmed.Length > MaxDeviceNameLength)
        {
            error = $"The device name must be {MaxDeviceNameLength} characters or fewer " +
                $"(you entered {trimmed.Length}).";
            return false;
        }

        foreach (char character in trimmed)
        {
            bool allowed = char.IsAsciiLetterOrDigit(character)
                || character == ' '
                || character == '-'
                || character == '_'
                || character == '.';

            if (!allowed)
            {
                error = $"The device name contains '{character}'. Use only letters, digits, spaces, '-', '_' or '.'.";
                return false;
            }
        }

        error = string.Empty;
        return true;
    }

    /// <summary>
    /// Converts a menu choice to a number and checks it is within the allowed range.
    /// </summary>
    /// <param name="input">The text typed by the user.</param>
    /// <param name="minimum">The lowest valid option.</param>
    /// <param name="maximum">The highest valid option.</param>
    /// <param name="choice">The chosen option, or 0 if the input is invalid.</param>
    /// <returns>True if the input is a whole number between minimum and maximum.</returns>
    public static bool TryParseMenuChoice(string? input, int minimum, int maximum, out int choice)
    {
        choice = 0;
        string trimmed = input?.Trim() ?? string.Empty;

        if (trimmed.Length == 0 || trimmed.Length > MaxMenuInputLength)
        {
            return false;
        }

        foreach (char character in trimmed)
        {
            if (!char.IsAsciiDigit(character))
            {
                return false;
            }
        }

        int value = int.Parse(trimmed, CultureInfo.InvariantCulture);
        if (value < minimum || value > maximum)
        {
            return false;
        }

        choice = value;
        return true;
    }

    /// <summary>
    /// Converts a status menu choice (1 = online, 2 = offline, 3 = maintenance) into a status.
    /// </summary>
    public static bool TryParseStatusChoice(string? input, out DeviceStatus status)
    {
        switch (input?.Trim())
        {
            case "1":
                status = DeviceStatus.Online;
                return true;
            case "2":
                status = DeviceStatus.Offline;
                return true;
            case "3":
                status = DeviceStatus.Maintenance;
                return true;
            default:
                status = DeviceStatus.Online;
                return false;
        }
    }
}
