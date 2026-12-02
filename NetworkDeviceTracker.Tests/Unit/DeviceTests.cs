using NetworkDeviceTracker.Models;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="Device"/>: construction rules, status changes and the
/// text-file record format.
/// </summary>
public class DeviceTests
{
    private readonly ITestOutputHelper _output;

    public DeviceTests(ITestOutputHelper output)
    {
        _output = output;
    }

    private static Ipv4Address Ip(string text)
    {
        Ipv4Address.TryParse(text, out Ipv4Address? address, out _);
        return address!;
    }

    [Fact]
    [Trait("TestId", "UT-DEV-01")]
    public void Constructor_ValidValues_DefaultsStatusToOnline()
    {
        var device = new Device("12345678", "Router-01", Ip("192.168.1.1"));

        _output.WriteLine($"Created: {device}");
        Assert.Equal("12345678", device.Id);
        Assert.Equal("Router-01", device.Name);
        Assert.Equal("192.168.1.1", device.IpAddress.ToString());
        Assert.Equal(DeviceStatus.Online, device.Status);
    }

    [Theory]
    [Trait("TestId", "UT-DEV-02")]
    [InlineData("1234567")]
    [InlineData("123456789")]
    [InlineData("1234567A")]
    [InlineData("")]
    public void Constructor_InvalidId_Throws(string badId)
    {
        Assert.Throws<ArgumentException>(() => new Device(badId, "Router-01", Ip("10.0.0.1")));
    }

    [Theory]
    [Trait("TestId", "UT-DEV-03")]
    [InlineData("")]
    [InlineData("Bad|Name")]
    public void Constructor_InvalidName_Throws(string badName)
    {
        Assert.Throws<ArgumentException>(() => new Device("12345678", badName, Ip("10.0.0.1")));
    }

    [Fact]
    [Trait("TestId", "UT-DEV-04")]
    public void ChangeStatus_DifferentStatus_UpdatesAndReturnsTrue()
    {
        var device = new Device("12345678", "Switch-02", Ip("10.0.0.2"));

        bool changed = device.ChangeStatus(DeviceStatus.Maintenance);

        Assert.True(changed);
        Assert.Equal(DeviceStatus.Maintenance, device.Status);
    }

    [Fact]
    [Trait("TestId", "UT-DEV-05")]
    public void ChangeStatus_SameStatus_ReturnsFalse()
    {
        var device = new Device("12345678", "Switch-02", Ip("10.0.0.2"));

        bool changed = device.ChangeStatus(DeviceStatus.Online);

        Assert.False(changed);
        Assert.Equal(DeviceStatus.Online, device.Status);
    }

    [Fact]
    [Trait("TestId", "UT-DEV-06")]
    public void ToFileRecord_UsesPipeSeparatedFormat()
    {
        var device = new Device("87654321", "Firewall A", Ip("172.16.0.1"), DeviceStatus.Offline);

        string record = device.ToFileRecord();

        _output.WriteLine($"Record: {record}");
        Assert.Equal("87654321|Firewall A|172.16.0.1|offline", record);
    }

    [Fact]
    [Trait("TestId", "UT-DEV-07")]
    public void TryParseRecord_RoundTrip_ReturnsEquivalentDevice()
    {
        var original = new Device("87654321", "Firewall A", Ip("172.16.0.1"), DeviceStatus.Maintenance);

        bool ok = Device.TryParseRecord(original.ToFileRecord(), out Device? parsed);

        Assert.True(ok);
        Assert.Equal(original.Id, parsed!.Id);
        Assert.Equal(original.Name, parsed.Name);
        Assert.Equal(original.IpAddress, parsed.IpAddress);
        Assert.Equal(original.Status, parsed.Status);
    }

    [Theory]
    [Trait("TestId", "UT-DEV-08")]
    [InlineData("")]
    [InlineData("12345678|Router|10.0.0.1")]
    [InlineData("12345678|Router|10.0.0.1|online|extra")]
    [InlineData("1234|Router|10.0.0.1|online")]
    [InlineData("12345678|Router|10.0.0|online")]
    [InlineData("12345678|Router|10.0.0.1|broken")]
    [InlineData("12345678||10.0.0.1|online")]
    public void TryParseRecord_MalformedLine_ReturnsFalse(string line)
    {
        bool ok = Device.TryParseRecord(line, out Device? parsed);

        _output.WriteLine($"Line '{line}' -> ok={ok}");
        Assert.False(ok);
        Assert.Null(parsed);
    }

    [Fact]
    [Trait("TestId", "UT-DEV-09")]
    public void TryParseRecord_StatusInAnyCase_IsAccepted()
    {
        bool ok = Device.TryParseRecord("12345678|Router|10.0.0.1|MAINTENANCE", out Device? parsed);

        Assert.True(ok);
        Assert.Equal(DeviceStatus.Maintenance, parsed!.Status);
    }
}
