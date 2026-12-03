using System.Text;
using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Tests.TestDoubles;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Integration;

/// <summary>
/// Stage 2 (integration) tests for <see cref="TextFileDeviceRepository"/> using real files in a
/// temporary folder: persistence between instances, the file format, recovery from bad data and
/// file-system errors.
/// </summary>
public sealed class TextFileDeviceRepositoryTests : IDisposable
{
    private readonly TempDirectory _temp = new TempDirectory();
    private readonly ITestOutputHelper _output;

    public TextFileDeviceRepositoryTests(ITestOutputHelper output)
    {
        _output = output;
    }

    public void Dispose()
    {
        _temp.Dispose();
    }

    private string DevicesPath => _temp.PathOf("devices.txt");

    private static Device MakeDevice(string id, string name, string ip, DeviceStatus status = DeviceStatus.Online)
    {
        return TestData.MakeDevice(id, name, ip, status);
    }

    [Fact]
    [Trait("TestId", "IT-REP-01")]
    public void LoadAll_FileMissing_ReturnsEmptyListWithoutCreatingFile()
    {
        var repository = new TextFileDeviceRepository(DevicesPath);

        IReadOnlyList<Device> devices = repository.LoadAll();

        Assert.Empty(devices);
        Assert.False(File.Exists(DevicesPath));
    }

    [Fact]
    [Trait("TestId", "IT-REP-02")]
    public void SaveAll_ThenLoadAllWithNewInstance_ReturnsSameDevices()
    {
        var original = new List<Device>
        {
            MakeDevice("12345678", "Router-01", "192.168.1.1"),
            MakeDevice("87654321", "Switch-02", "192.168.1.2", DeviceStatus.Maintenance),
        };
        new TextFileDeviceRepository(DevicesPath).SaveAll(original);

        // A brand-new repository simulates restarting the application.
        IReadOnlyList<Device> loaded = new TextFileDeviceRepository(DevicesPath).LoadAll();

        _output.WriteLine(File.ReadAllText(DevicesPath));
        Assert.Equal(2, loaded.Count);
        Assert.Equal("12345678", loaded[0].Id);
        Assert.Equal("Router-01", loaded[0].Name);
        Assert.Equal("192.168.1.1", loaded[0].IpAddress.ToString());
        Assert.Equal(DeviceStatus.Online, loaded[0].Status);
        Assert.Equal("87654321", loaded[1].Id);
        Assert.Equal("Switch-02", loaded[1].Name);
        Assert.Equal("192.168.1.2", loaded[1].IpAddress.ToString());
        Assert.Equal(DeviceStatus.Maintenance, loaded[1].Status);
    }

    [Fact]
    [Trait("TestId", "IT-REP-03")]
    public void SaveAll_WritesHeaderThenOneLinePerDevice()
    {
        var repository = new TextFileDeviceRepository(DevicesPath);

        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1") });

        string[] lines = File.ReadAllLines(DevicesPath);
        _output.WriteLine(string.Join(Environment.NewLine, lines));
        Assert.Equal(2, lines.Length);
        Assert.StartsWith("#", lines[0]);
        Assert.Equal("12345678|Router-01|10.0.0.1|online", lines[1]);
    }

    [Fact]
    [Trait("TestId", "IT-REP-04")]
    public void SaveAll_FolderMissing_CreatesFolderAndFile()
    {
        string nestedPath = Path.Combine(_temp.DirectoryPath, "NewFolder", "devices.txt");
        var repository = new TextFileDeviceRepository(nestedPath);

        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1") });

        Assert.True(File.Exists(nestedPath));
    }

    [Fact]
    [Trait("TestId", "IT-REP-05")]
    public void LoadAll_MalformedLines_AreSkippedAndCounted()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            "# header",
            "12345678|Router-01|10.0.0.1|online",
            "this line is rubbish",
            "1234|Short-Id|10.0.0.2|online",
            "87654321|Switch-02|10.0.0.300|online",
            "11111111|Printer|10.0.0.4|unknown",
            "22222222|Server-01|10.0.0.5|offline",
        });
        var repository = new TextFileDeviceRepository(DevicesPath);

        IReadOnlyList<Device> devices = repository.LoadAll();

        _output.WriteLine($"Loaded {devices.Count}, skipped {repository.LastSkippedLineCount}");
        Assert.Equal(2, devices.Count);
        Assert.Equal(4, repository.LastSkippedLineCount);
    }

    [Fact]
    [Trait("TestId", "IT-REP-06")]
    public void SaveAll_AfterLoadingBadLines_MovesThemToRejectedFile()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            "12345678|Router-01|10.0.0.1|online",
            "this line is rubbish",
        });
        var repository = new TextFileDeviceRepository(DevicesPath);
        IReadOnlyList<Device> devices = repository.LoadAll();

        repository.SaveAll(devices);

        string rejectedPath = _temp.PathOf("devices_rejected.txt");
        Assert.True(File.Exists(rejectedPath));
        string rejected = File.ReadAllText(rejectedPath);
        _output.WriteLine(rejected);
        Assert.Contains("this line is rubbish", rejected);
        Assert.DoesNotContain("rubbish", File.ReadAllText(DevicesPath));
        Assert.Equal(0, repository.LastSkippedLineCount);
    }

    [Fact]
    [Trait("TestId", "IT-REP-07")]
    public void LoadAll_FileStartingWithUtf8Bom_ReadsFirstRecord()
    {
        File.WriteAllText(DevicesPath, "12345678|Router-01|10.0.0.1|online" + Environment.NewLine,
            new UTF8Encoding(encoderShouldEmitUTF8Identifier: true));
        var repository = new TextFileDeviceRepository(DevicesPath);

        IReadOnlyList<Device> devices = repository.LoadAll();

        Assert.Single(devices);
        Assert.Equal("12345678", devices[0].Id);
        Assert.Equal(0, repository.LastSkippedLineCount);
    }

    [Fact]
    [Trait("TestId", "IT-REP-08")]
    public void LoadAll_DuplicateIdOrIpInFile_KeepsFirstAndSkipsDuplicates()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            "12345678|Router-01|10.0.0.1|online",
            "12345678|Router-copy|10.0.0.9|online",  // duplicate ID
            "87654321|Switch-02|10.0.0.1|offline",   // duplicate IP
        });
        var repository = new TextFileDeviceRepository(DevicesPath);

        IReadOnlyList<Device> devices = repository.LoadAll();

        Assert.Single(devices);
        Assert.Equal("Router-01", devices[0].Name);
        Assert.Equal(2, repository.LastSkippedLineCount);
    }

    [Fact]
    [Trait("TestId", "IT-REP-09")]
    public void SaveAll_ReadOnlyFile_ThrowsDataStoreExceptionAndLeavesFileUnchanged()
    {
        var repository = new TextFileDeviceRepository(DevicesPath);
        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1") });
        string before = File.ReadAllText(DevicesPath);
        File.SetAttributes(DevicesPath, FileAttributes.ReadOnly);

        var exception = Assert.Throws<DataStoreException>(() =>
            repository.SaveAll(new[] { MakeDevice("87654321", "Switch-02", "10.0.0.2") }));

        _output.WriteLine($"Message: {exception.Message}");
        Assert.Equal(before, File.ReadAllText(DevicesPath));
        Assert.False(File.Exists(DevicesPath + ".tmp"));
    }

    [Fact]
    [Trait("TestId", "IT-REP-10")]
    public void SaveAll_ExistingFile_KeepsPreviousVersionAsBackup()
    {
        var repository = new TextFileDeviceRepository(DevicesPath);
        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1") });

        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1", DeviceStatus.Offline) });

        string backup = File.ReadAllText(_temp.PathOf("devices.bak"));
        Assert.Contains("12345678|Router-01|10.0.0.1|online", backup);
        Assert.Contains("12345678|Router-01|10.0.0.1|offline", File.ReadAllText(DevicesPath));
    }

    [Fact]
    [Trait("TestId", "IT-REP-11")]
    public void SaveAll_Succeeds_LeavesNoTemporaryFile()
    {
        var repository = new TextFileDeviceRepository(DevicesPath);

        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1") });

        Assert.False(File.Exists(DevicesPath + ".tmp"));
    }

    [Fact]
    [Trait("TestId", "IT-REP-12")]
    public void LoadAll_BlankLinesAndCommentLines_AreIgnoredNotCountedAsErrors()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            "# ID|Name|IPAddress|Status",
            "",
            "12345678|Router-01|10.0.0.1|online",
            "   ",
            "# another comment",
        });
        var repository = new TextFileDeviceRepository(DevicesPath);

        IReadOnlyList<Device> devices = repository.LoadAll();

        Assert.Single(devices);
        Assert.Equal(0, repository.LastSkippedLineCount);
    }

    [Fact]
    [Trait("TestId", "IT-REP-13")]
    public void SaveAll_AfterReadOnlyFailure_SucceedsOnceFileIsWritableAgain()
    {
        var repository = new TextFileDeviceRepository(DevicesPath);
        repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1") });
        File.SetAttributes(DevicesPath, FileAttributes.ReadOnly);
        Assert.Throws<DataStoreException>(() =>
            repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1", DeviceStatus.Offline) }));

        // The user fixes the problem by making devices.txt writable again, then retries.
        File.SetAttributes(DevicesPath, FileAttributes.Normal);
        Exception? retryError = Record.Exception(() =>
            repository.SaveAll(new[] { MakeDevice("12345678", "Router-01", "10.0.0.1", DeviceStatus.Offline) }));

        _output.WriteLine($"Retry error: {retryError?.Message ?? "<none>"}");
        Assert.Null(retryError);
        Assert.Contains("|offline", File.ReadAllText(DevicesPath));
    }

    [Fact]
    [Trait("TestId", "IT-REP-14")]
    public void SaveAll_FailsWhileBadLinesPending_DoesNotWriteRejectedFile()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            "12345678|Router-01|10.0.0.1|online",
            "this line is rubbish",
        });
        var repository = new TextFileDeviceRepository(DevicesPath);
        IReadOnlyList<Device> devices = repository.LoadAll();
        File.SetAttributes(DevicesPath, FileAttributes.ReadOnly);

        Assert.Throws<DataStoreException>(() => repository.SaveAll(devices));

        // The save failed, so devices.txt still contains the bad line; it must not also have been
        // copied to the rejected file (otherwise it would be copied again on every retry). Since the
        // BUG-04 fix the rejected file is opened before devices.txt is replaced, so it may exist but
        // must not contain the line.
        string rejectedPath = _temp.PathOf("devices_rejected.txt");
        Assert.True(!File.Exists(rejectedPath) || !File.ReadAllText(rejectedPath).Contains("rubbish"));
        Assert.Equal(1, repository.LastSkippedLineCount);
    }

    [Fact]
    [Trait("TestId", "IT-REP-15")]
    public void SaveAll_RejectedFileReadOnly_StopsBeforeReplacingDevicesFile()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            "12345678|Router-01|10.0.0.1|online",
            "this line is rubbish",
        });
        string rejectedPath = _temp.PathOf("devices_rejected.txt");
        File.WriteAllText(rejectedPath, "older rejected line" + Environment.NewLine);
        File.SetAttributes(rejectedPath, FileAttributes.ReadOnly);
        string before = File.ReadAllText(DevicesPath);
        var repository = new TextFileDeviceRepository(DevicesPath);
        IReadOnlyList<Device> devices = repository.LoadAll();

        var exception = Assert.Throws<DataStoreException>(() => repository.SaveAll(devices));

        // A failed save must leave devices.txt exactly as it was, so the damaged line is not lost.
        bool unchanged = before == File.ReadAllText(DevicesPath);
        _output.WriteLine($"Exception: {exception.GetType().Name}; devices.txt unchanged: {unchanged}; " +
            $"lines still waiting to be moved: {repository.LastSkippedLineCount}");
        Assert.True(unchanged);
        Assert.Equal(1, repository.LastSkippedLineCount);
    }
}
