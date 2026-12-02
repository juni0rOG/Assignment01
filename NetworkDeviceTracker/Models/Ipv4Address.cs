using System.Globalization;

namespace NetworkDeviceTracker.Models;

/// <summary>
/// An immutable IPv4 address in dotted-quad form, for example 192.168.1.10.
/// The only way to create one is <see cref="TryParse"/>, so every instance is guaranteed to be valid.
/// </summary>
public sealed class Ipv4Address
{
    /// <summary>An IPv4 address always has exactly four parts (octets).</summary>
    public const int OctetCount = 4;

    private const int MaxOctetValue = 255;
    private const int MaxOctetDigits = 3;

    // The four numbers of the address, stored in an array (one byte = 0 to 255 per octet).
    private readonly byte[] _octets;

    private Ipv4Address(byte[] octets)
    {
        _octets = octets;
    }

    /// <summary>
    /// Validates and converts text such as "192.168.1.10" into an <see cref="Ipv4Address"/>.
    /// Rules: exactly four parts separated by dots, each part 1-3 ASCII digits, value 0-255,
    /// and no leading zeros (so "010" cannot be confused with an octal number).
    /// </summary>
    /// <param name="text">The text typed by the user or read from the file.</param>
    /// <param name="address">The parsed address, or null when the text is invalid.</param>
    /// <param name="error">A user-friendly reason when the text is invalid; otherwise empty.</param>
    /// <returns>True if the text is a valid IPv4 address.</returns>
    public static bool TryParse(string? text, out Ipv4Address? address, out string error)
    {
        address = null;

        if (string.IsNullOrWhiteSpace(text))
        {
            error = "The IP address cannot be empty.";
            return false;
        }

        string[] parts = text.Trim().Split('.');
        if (parts.Length != OctetCount)
        {
            error = "An IP address must have exactly 4 numbers separated by dots, e.g. 192.168.1.10.";
            return false;
        }

        byte[] octets = new byte[OctetCount];
        for (int i = 0; i < OctetCount; i++)
        {
            string part = parts[i];
            int position = i + 1;

            if (part.Length == 0 || part.Length > MaxOctetDigits || !ContainsOnlyAsciiDigits(part))
            {
                error = $"Part {position} of the IP address (\"{part}\") " +
                    $"must be a whole number from 0 to {MaxOctetValue}.";
                return false;
            }

            if (part.Length > 1 && part[0] == '0')
            {
                error = $"Part {position} of the IP address (\"{part}\") must not start with a zero.";
                return false;
            }

            int value = int.Parse(part, CultureInfo.InvariantCulture);
            if (value > MaxOctetValue)
            {
                error = $"Part {position} of the IP address ({value}) is larger than {MaxOctetValue}.";
                return false;
            }

            octets[i] = (byte)value;
        }

        address = new Ipv4Address(octets);
        error = string.Empty;
        return true;
    }

    /// <summary>
    /// Calculates the address as a single 32-bit number (base-256 place values), e.g.
    /// 192.168.1.10 = 192*256^3 + 168*256^2 + 1*256 + 10 = 3232235786.
    /// Used to sort devices in true network order and to compare addresses.
    /// </summary>
    public uint ToUInt32()
    {
        uint value = 0;
        foreach (byte octet in _octets)
        {
            value = (value * 256) + octet;
        }

        return value;
    }

    /// <summary>Returns the address in normalised dotted-quad form, e.g. "10.0.0.1".</summary>
    public override string ToString()
    {
        string[] parts = new string[OctetCount];
        for (int i = 0; i < OctetCount; i++)
        {
            parts[i] = _octets[i].ToString(CultureInfo.InvariantCulture);
        }

        return string.Join(".", parts);
    }

    /// <summary>Two addresses are equal when their numeric values are equal.</summary>
    public override bool Equals(object? obj)
    {
        return obj is Ipv4Address other && other.ToUInt32() == ToUInt32();
    }

    /// <inheritdoc />
    public override int GetHashCode()
    {
        return ToUInt32().GetHashCode();
    }

    private static bool ContainsOnlyAsciiDigits(string text)
    {
        foreach (char character in text)
        {
            if (!char.IsAsciiDigit(character))
            {
                return false;
            }
        }

        return true;
    }
}
