using NetworkDeviceTracker.Models;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for the <see cref="DeviceStatus"/> text mapping in
/// <see cref="DeviceStatusExtensions"/>.
/// </summary>
public sealed class DeviceStatusTests
{
    [Theory]
    [Trait("TestId", "UT-STS-01")]
    [InlineData(DeviceStatus.Online, "online")]
    [InlineData(DeviceStatus.Offline, "offline")]
    [InlineData(DeviceStatus.Maintenance, "maintenance")]
    public void ToDisplayText_AndTryParseStoredText_RoundTrip(DeviceStatus status, string text)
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
