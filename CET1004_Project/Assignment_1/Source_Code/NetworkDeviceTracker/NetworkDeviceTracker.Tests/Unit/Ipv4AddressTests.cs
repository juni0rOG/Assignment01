using NetworkDeviceTracker.Models;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="Ipv4Address"/>: valid input, boundary values and invalid formats.
/// </summary>
public sealed class Ipv4AddressTests
{
    private readonly ITestOutputHelper _output;

    public Ipv4AddressTests(ITestOutputHelper output)
    {
        _output = output;
    }

    [Theory]
    [Trait("TestId", "UT-IP-01")]
    [InlineData("192.168.1.10", "192.168.1.10")]
    [InlineData("10.0.0.1", "10.0.0.1")]
    [InlineData("  172.16.5.4  ", "172.16.5.4")]
    public void TryParse_ValidAddress_ReturnsTrueAndNormalisedText(string input, string expected)
    {
        bool ok = Ipv4Address.TryParse(input, out Ipv4Address? address, out string error);

        _output.WriteLine($"Input '{input}' -> ok={ok}, address='{address}', error='{error}'");
        Assert.True(ok);
        Assert.NotNull(address);
        Assert.Equal(expected, address!.ToString());
        Assert.Equal(string.Empty, error);
    }

    [Theory]
    [Trait("TestId", "UT-IP-02")]
    [InlineData("0.0.0.0")]
    [InlineData("255.255.255.255")]
    [InlineData("0.255.0.255")]
    public void TryParse_OctetBoundaryValues_AreAccepted(string input)
    {
        bool ok = Ipv4Address.TryParse(input, out Ipv4Address? address, out string error);

        _output.WriteLine($"Input '{input}' -> ok={ok}, address='{address}', error='{error}'");
        Assert.True(ok);
        Assert.Equal(input, address!.ToString());
    }

    [Theory]
    [Trait("TestId", "UT-IP-03")]
    [InlineData("256.1.1.1")]
    [InlineData("1.1.1.256")]
    [InlineData("999.1.1.1")]
    [InlineData("-1.1.1.1")]
    [InlineData("1.1.1.1000")]
    public void TryParse_OctetOutOfRange_IsRejected(string input)
    {
        bool ok = Ipv4Address.TryParse(input, out Ipv4Address? address, out string error);

        _output.WriteLine($"Input '{input}' -> ok={ok}, error='{error}'");
        Assert.False(ok);
        Assert.Null(address);
        Assert.False(string.IsNullOrWhiteSpace(error));
    }

    [Theory]
    [Trait("TestId", "UT-IP-04")]
    [InlineData("192.168.1")]
    [InlineData("192.168.1.1.1")]
    [InlineData("10")]
    [InlineData("1.2.3.4.")]
    [InlineData(".1.2.3")]
    [InlineData("1..2.3")]
    public void TryParse_WrongNumberOfParts_IsRejected(string input)
    {
        bool ok = Ipv4Address.TryParse(input, out Ipv4Address? address, out string error);

        _output.WriteLine($"Input '{input}' -> ok={ok}, error='{error}'");
        Assert.False(ok);
        Assert.Null(address);
    }

    [Theory]
    [Trait("TestId", "UT-IP-05")]
    [InlineData("192.168.+1.1")]
    [InlineData("192.168. 1.1")]
    [InlineData("192.168.a.1")]
    [InlineData("abc")]
    [InlineData("192,168,1,1")]
    [InlineData("1.2.3.٤")] // Arabic-Indic digit four: char.IsDigit is true, but it is not an ASCII digit
    public void TryParse_NonDigitCharacters_AreRejected(string input)
    {
        bool ok = Ipv4Address.TryParse(input, out Ipv4Address? address, out string error);

        _output.WriteLine($"Input '{input}' -> ok={ok}, error='{error}'");
        Assert.False(ok);
        Assert.Null(address);
    }

    [Theory]
    [Trait("TestId", "UT-IP-06")]
    [InlineData("")]
    [InlineData("   ")]
    [InlineData(null)]
    public void TryParse_EmptyInput_IsRejected(string? input)
    {
        bool ok = Ipv4Address.TryParse(input, out Ipv4Address? address, out string error);

        _output.WriteLine($"Input '{input ?? "<null>"}' -> ok={ok}, error='{error}'");
        Assert.False(ok);
        Assert.Null(address);
        Assert.False(string.IsNullOrWhiteSpace(error));
    }

    [Theory]
    [Trait("TestId", "UT-IP-07")]
    [InlineData("192.168.01.1")]
    [InlineData("010.0.0.1")]
    [InlineData("1.2.3.00")]
    public void TryParse_LeadingZeros_AreRejected(string input)
    {
        bool ok = Ipv4Address.TryParse(input, out _, out string error);

        _output.WriteLine($"Input '{input}' -> ok={ok}, error='{error}'");
        Assert.False(ok);
    }

    [Theory]
    [Trait("TestId", "UT-IP-08")]
    [InlineData("0.0.0.0", 0u)]
    [InlineData("0.0.0.1", 1u)]
    [InlineData("0.0.1.0", 256u)]
    [InlineData("192.168.1.10", 3232235786u)]
    [InlineData("255.255.255.255", 4294967295u)]
    public void ToUInt32_CalculatesNumericValue(string input, uint expected)
    {
        Ipv4Address.TryParse(input, out Ipv4Address? address, out _);

        uint actual = address!.ToUInt32();

        _output.WriteLine($"Input '{input}' -> {actual}");
        Assert.Equal(expected, actual);
    }

    [Fact]
    [Trait("TestId", "UT-IP-09")]
    public void ToUInt32_AddressAbove128_SortsAfterLowerAddress()
    {
        Ipv4Address.TryParse("128.0.0.0", out Ipv4Address? high, out _);
        Ipv4Address.TryParse("127.255.255.255", out Ipv4Address? low, out _);

        _output.WriteLine($"128.0.0.0 -> {high!.ToUInt32()}, 127.255.255.255 -> {low!.ToUInt32()}");
        Assert.True(high.ToUInt32() > low.ToUInt32());
    }

    [Fact]
    [Trait("TestId", "UT-IP-10")]
    public void Equals_SameAddressDifferentWhitespace_AreEqual()
    {
        Ipv4Address.TryParse("10.1.1.1", out Ipv4Address? first, out _);
        Ipv4Address.TryParse(" 10.1.1.1 ", out Ipv4Address? second, out _);
        Ipv4Address.TryParse("10.1.1.2", out Ipv4Address? other, out _);

        Assert.Equal(first, second);
        Assert.Equal(first!.GetHashCode(), second!.GetHashCode());
        Assert.NotEqual(first, other);
    }
}
