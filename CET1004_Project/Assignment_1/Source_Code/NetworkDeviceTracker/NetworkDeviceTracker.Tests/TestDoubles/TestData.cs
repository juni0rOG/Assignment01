using NetworkDeviceTracker.Models;

namespace NetworkDeviceTracker.Tests.TestDoubles;

/// <summary>
/// Shared helpers that build valid test objects, so every test class creates devices the same way.
/// </summary>
public static class TestData
{
    /// <summary>Parses an IP address that the test knows is valid.</summary>
    public static Ipv4Address Ip(string text)
    {
        if (!Ipv4Address.TryParse(text, out Ipv4Address? address, out string error) || address is null)
        {
            throw new ArgumentException($"Test data error: '{text}' is not a valid IP address ({error}).");
        }

        return address;
    }

    /// <summary>Creates a device from simple values.</summary>
    public static Device MakeDevice(string id, string name, string ip, DeviceStatus status = DeviceStatus.Online)
    {
        return new Device(id, name, Ip(ip), status);
    }
}
