using System.Text.RegularExpressions;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Tests.TestDoubles;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Integration;

/// <summary>
/// Stage 2 (integration) tests for <see cref="ActivityLog"/> using a real log file.
/// </summary>
public sealed class ActivityLogTests : IDisposable
{
    private readonly TempDirectory _temp = new TempDirectory();
    private readonly ITestOutputHelper _output;

    public ActivityLogTests(ITestOutputHelper output)
    {
        _output = output;
    }

    public void Dispose()
    {
        _temp.Dispose();
    }

    [Fact]
    [Trait("TestId", "IT-LOG-01")]
    public void Record_WritesTimestampedLineInExpectedFormat()
    {
        var log = new ActivityLog(_temp.PathOf("activity_log.txt"));

        bool written = log.Record("ADD", "12345678", "Router-01 10.0.0.1 online");

        string line = File.ReadAllLines(_temp.PathOf("activity_log.txt")).Single();
        _output.WriteLine(line);
        Assert.True(written);
        var expectedFormat = new Regex(
            @"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \| ADD +\| 12345678 \| Router-01 10\.0\.0\.1 online$");
        Assert.Matches(expectedFormat, line);
    }

    [Fact]
    [Trait("TestId", "IT-LOG-02")]
    public void Record_CalledTwice_AppendsRatherThanOverwrites()
    {
        var log = new ActivityLog(_temp.PathOf("activity_log.txt"));

        log.Record("ADD", "12345678", "first");
        log.Record("UPDATE", "12345678", "second");

        string[] lines = File.ReadAllLines(_temp.PathOf("activity_log.txt"));
        Assert.Equal(2, lines.Length);
        Assert.EndsWith("first", lines[0]);
        Assert.EndsWith("second", lines[1]);
    }

    [Fact]
    [Trait("TestId", "IT-LOG-03")]
    public void ReadRecent_ReturnsLastEntriesOldestFirst()
    {
        var log = new ActivityLog(_temp.PathOf("activity_log.txt"));
        for (int i = 1; i <= 5; i++)
        {
            log.Record("ADD", "1000000" + i, "entry " + i);
        }

        IReadOnlyList<string> recent = log.ReadRecent(3);

        Assert.Equal(3, recent.Count);
        Assert.EndsWith("entry 3", recent[0]);
        Assert.EndsWith("entry 5", recent[2]);
    }

    [Fact]
    [Trait("TestId", "IT-LOG-04")]
    public void ReadRecent_NoLogFile_ReturnsEmptyList()
    {
        var log = new ActivityLog(_temp.PathOf("missing_log.txt"));

        Assert.Empty(log.ReadRecent(10));
    }

    [Fact]
    [Trait("TestId", "IT-LOG-05")]
    public void Record_LogFileReadOnly_ReturnsFalseInsteadOfThrowing()
    {
        string path = _temp.PathOf("activity_log.txt");
        File.WriteAllText(path, "existing" + Environment.NewLine);
        File.SetAttributes(path, FileAttributes.ReadOnly);
        var log = new ActivityLog(path);

        bool written = log.Record("ADD", "12345678", "should not be written");

        Assert.False(written);
        Assert.Equal("existing" + Environment.NewLine, File.ReadAllText(path));
    }
}
