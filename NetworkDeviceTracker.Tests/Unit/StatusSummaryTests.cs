using NetworkDeviceTracker.Models;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="StatusSummary"/> and the <see cref="DeviceStatus"/> text mapping.
/// </summary>
public class StatusSummaryTests
{
    private readonly ITestOutputHelper _output;

    public StatusSummaryTests(ITestOutputHelper output)
    {
        _output = output;
    }

    private static Device MakeDevice(string id, string ip, DeviceStatus status)
    {
        Ipv4Address.TryParse(ip, out Ipv4Address? address, out _);
        return new Device(id, "Device-" + id, address!, status);
    }

    [Fact]
    [Trait("TestId", "UT-SUM-01")]
    public void Summary_NoDevices_AllCountsAndPercentagesAreZero()
    {
        var summary = new StatusSummary(new List<Device>());

        _output.WriteLine(summary.ToDisplayText());
        Assert.Equal(0, summary.Total);
        Assert.Equal(0, summary.GetCount(DeviceStatus.Online));
        Assert.Equal(0.0, summary.GetPercentage(DeviceStatus.Online));
        Assert.Equal(0.0, summary.GetPercentage(DeviceStatus.Offline));
    }

    [Fact]
    [Trait("TestId", "UT-SUM-02")]
    public void Summary_MixedDevices_CalculatesCountsAndPercentages()
    {
        var devices = new List<Device>
        {
            MakeDevice("10000001", "10.0.0.1", DeviceStatus.Online),
            MakeDevice("10000002", "10.0.0.2", DeviceStatus.Online),
            MakeDevice("10000003", "10.0.0.3", DeviceStatus.Online),
            MakeDevice("10000004", "10.0.0.4", DeviceStatus.Offline),
        };

        var summary = new StatusSummary(devices);

        _output.WriteLine(summary.ToDisplayText());
        Assert.Equal(4, summary.Total);
        Assert.Equal(3, summary.GetCount(DeviceStatus.Online));
        Assert.Equal(75.0, summary.GetPercentage(DeviceStatus.Online));
        Assert.Equal(25.0, summary.GetPercentage(DeviceStatus.Offline));
        Assert.Equal(0.0, summary.GetPercentage(DeviceStatus.Maintenance));
    }

    [Fact]
    [Trait("TestId", "UT-SUM-03")]
    public void ToDisplayText_OneOfEach_ShowsOneDecimalPlaceInvariantCulture()
    {
        var devices = new List<Device>
        {
            MakeDevice("10000001", "10.0.0.1", DeviceStatus.Online),
            MakeDevice("10000002", "10.0.0.2", DeviceStatus.Offline),
            MakeDevice("10000003", "10.0.0.3", DeviceStatus.Maintenance),
        };

        string text = new StatusSummary(devices).ToDisplayText();

        _output.WriteLine(text);
        Assert.Contains("online: 1 (33.3%)", text);
        Assert.Contains("offline: 1 (33.3%)", text);
        Assert.Contains("maintenance: 1 (33.3%)", text);
        Assert.Contains("Total: 3", text);
    }

    [Theory]
    [Trait("TestId", "UT-STS-01")]
    [InlineData(DeviceStatus.Online, "online")]
    [InlineData(DeviceStatus.Offline, "offline")]
    [InlineData(DeviceStatus.Maintenance, "maintenance")]
    public void StatusText_RoundTrips(DeviceStatus status, string text)
    {
        Assert.Equal(text, status.ToDisplayText());
        Assert.True(DeviceStatusExtensions.TryParseStoredText(text, out DeviceStatus parsed));
        Assert.Equal(status, parsed);
    }

    [Theory]
    [Trait("TestId", "UT-STS-02")]
    [InlineData("1")]
    [InlineData("7")]
    [InlineData("online, offline")]
    [InlineData("")]
    [InlineData(null)]
    [InlineData("on line")]
    public void TryParseStoredText_UnknownText_ReturnsFalse(string? text)
    {
        Assert.False(DeviceStatusExtensions.TryParseStoredText(text, out _));
    }
}
