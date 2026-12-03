using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Validation;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="InputValidator"/>: device IDs, device names, menu choices
/// and status choices, with boundary values on every length limit.
/// </summary>
public sealed class InputValidatorTests
{
    private readonly ITestOutputHelper _output;

    public InputValidatorTests(ITestOutputHelper output)
    {
        _output = output;
    }

    [Theory]
    [Trait("TestId", "UT-VAL-01")]
    [InlineData("12345678", true)]
    [InlineData("10000000", true)]
    [InlineData("99999999", true)]
    [InlineData("1234567", false)]   // 7 digits: one below the boundary
    [InlineData("123456789", false)] // 9 digits: one above the boundary
    [InlineData("1234567A", false)]
    [InlineData("1234 678", false)]
    [InlineData("", false)]
    [InlineData(null, false)]
    [InlineData("١٢٣٤٥٦٧٨", false)] // non-ASCII digits
    public void IsValidDeviceId_ChecksExactlyEightAsciiDigits(string? id, bool expected)
    {
        bool actual = InputValidator.IsValidDeviceId(id);

        _output.WriteLine($"Id '{id ?? "<null>"}' -> {actual}");
        Assert.Equal(expected, actual);
    }

    [Theory]
    [Trait("TestId", "UT-VAL-02")]
    [InlineData("R", true)]                                 // 1 character: lower boundary
    [InlineData("Router-01", true)]
    [InlineData("Core_Switch.2 Floor", true)]
    [InlineData("ABCDEFGHIJABCDEFGHIJABCDEFGHIJ", true)]    // 30 characters: upper boundary
    [InlineData("ABCDEFGHIJABCDEFGHIJABCDEFGHIJK", false)]  // 31 characters: above the boundary
    [InlineData("", false)]
    [InlineData("   ", false)]
    [InlineData(null, false)]
    [InlineData("Router|01", false)]                        // the file field separator
    [InlineData("Router#1", false)]
    [InlineData("Café", false)]                        // non-ASCII letter
    public void IsValidDeviceName_EnforcesLengthAndCharacters(string? name, bool expected)
    {
        bool actual = InputValidator.IsValidDeviceName(name, out string error);

        _output.WriteLine($"Name '{name ?? "<null>"}' -> {actual} '{error}'");
        Assert.Equal(expected, actual);
        Assert.Equal(expected, error.Length == 0);
    }

    [Fact]
    [Trait("TestId", "UT-VAL-03")]
    public void IsValidDeviceName_SurroundingSpaces_AreIgnoredForLength()
    {
        Assert.True(InputValidator.IsValidDeviceName("  ABCDEFGHIJABCDEFGHIJABCDEFGHIJ  ", out _));
    }

    [Theory]
    [Trait("TestId", "UT-VAL-04")]
    [InlineData("0", true, 0)]
    [InlineData("5", true, 5)]
    [InlineData(" 3 ", true, 3)]
    [InlineData("6", false, 0)]
    [InlineData("-1", false, 0)]
    [InlineData("abc", false, 0)]
    [InlineData("", false, 0)]
    [InlineData(null, false, 0)]
    [InlineData("99999999999", false, 0)]
    public void TryParseMenuChoice_AcceptsOnlyNumbersInRange(string? input, bool expectedOk, int expectedChoice)
    {
        bool ok = InputValidator.TryParseMenuChoice(input, 0, 5, out int choice);

        _output.WriteLine($"Menu input '{input ?? "<null>"}' -> ok={ok}, choice={choice}");
        Assert.Equal(expectedOk, ok);
        Assert.Equal(expectedChoice, choice);
    }

    [Theory]
    [Trait("TestId", "UT-VAL-05")]
    [InlineData("1", true, DeviceStatus.Online)]
    [InlineData("2", true, DeviceStatus.Offline)]
    [InlineData(" 3 ", true, DeviceStatus.Maintenance)]
    [InlineData("0", false, DeviceStatus.Online)]
    [InlineData("4", false, DeviceStatus.Online)]
    [InlineData("online", false, DeviceStatus.Online)]
    [InlineData("", false, DeviceStatus.Online)]
    public void TryParseStatusChoice_AcceptsOneToThree(string input, bool expectedOk, DeviceStatus expectedStatus)
    {
        bool ok = InputValidator.TryParseStatusChoice(input, out DeviceStatus status);

        Assert.Equal(expectedOk, ok);
        if (expectedOk)
        {
            Assert.Equal(expectedStatus, status);
        }
    }
}
