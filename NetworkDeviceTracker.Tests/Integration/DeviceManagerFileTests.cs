using System.Diagnostics;
using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.Tests.TestDoubles;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Integration;

/// <summary>
/// Stage 2 (integration) tests: <see cref="DeviceManager"/> working with the real
/// <see cref="TextFileDeviceRepository"/> and <see cref="ActivityLog"/> files, including
/// persistence between runs, in-place record updates and a performance measurement.
/// </summary>
public sealed class DeviceManagerFileTests : IDisposable
{
    private readonly TempDirectory _temp = new TempDirectory();
    private readonly ITestOutputHelper _output;

    public DeviceManagerFileTests(ITestOutputHelper output)
    {
        _output = output;
    }

    public void Dispose()
    {
        _temp.Dispose();
    }

    private string DevicesPath => _temp.PathOf("devices.txt");

    private string LogPath => _temp.PathOf("activity_log.txt");

    /// <summary>Creates a manager the same way Program does; calling it again simulates a restart.</summary>
    private DeviceManager StartApplication()
    {
        return new DeviceManager(
            new TextFileDeviceRepository(DevicesPath),
            new DeviceIdGenerator(new Random()),
            new ActivityLog(LogPath));
    }

    [Fact]
    [Trait("TestId", "IT-MGR-01")]
    public void AddDevice_DataSurvivesApplicationRestart()
    {
        DeviceManager firstRun = StartApplication();
        string id = firstRun.GenerateNewDeviceId();
        Assert.True(firstRun.AddDevice(id, "Router-01", "192.168.1.1").Success);

        DeviceManager secondRun = StartApplication();
        Device? reloaded = secondRun.FindById(id);

        _output.WriteLine(File.ReadAllText(DevicesPath));
        Assert.NotNull(reloaded);
        Assert.Equal("Router-01", reloaded!.Name);
        Assert.Equal(DeviceStatus.Online, reloaded.Status);
    }

    [Fact]
    [Trait("TestId", "IT-MGR-02")]
    public void UpdateDeviceStatus_RewritesOnlyTheMatchingLineInPlace()
    {
        File.WriteAllLines(DevicesPath, new[]
        {
            TextFileDeviceRepository.HeaderLine,
            "33333333|Printer-03|10.0.0.30|online",
            "11111111|Router-01|10.0.0.1|online",
            "22222222|Switch-02|10.0.0.2|offline",
        });
        string[] before = File.ReadAllLines(DevicesPath);

        OperationResult result = StartApplication().UpdateDeviceStatus("11111111", DeviceStatus.Maintenance);

        string[] after = File.ReadAllLines(DevicesPath);
        _output.WriteLine(string.Join(Environment.NewLine, after));
        Assert.True(result.Success);
        Assert.Equal(before.Length, after.Length);           // no record added or removed
        Assert.Equal(before[0], after[0]);
        Assert.Equal(before[1], after[1]);                   // other records untouched and in the same order
        Assert.Equal("11111111|Router-01|10.0.0.1|maintenance", after[2]);
        Assert.Equal(before[3], after[3]);
    }

    [Fact]
    [Trait("TestId", "IT-MGR-03")]
    public void AddDeviceAndUpdateDeviceStatus_AreRecordedInActivityLog()
    {
        DeviceManager manager = StartApplication();
        string id = manager.GenerateNewDeviceId();
        manager.AddDevice(id, "Router-01", "192.168.1.1");
        manager.UpdateDeviceStatus(id, DeviceStatus.Offline);

        string[] lines = File.ReadAllLines(LogPath);

        _output.WriteLine(string.Join(Environment.NewLine, lines));
        Assert.Equal(2, lines.Length);
        Assert.Contains("| ADD    | " + id, lines[0]);
        Assert.Contains("| UPDATE | " + id + " | online -> offline", lines[1]);
    }

    [Fact]
    [Trait("TestId", "IT-MGR-04")]
    public void AddDevice_NoDevicesFileYet_CreatesFileWithHeaderAndRecord()
    {
        DeviceManager manager = StartApplication();

        manager.AddDevice("12345678", "Router-01", "192.168.1.1");

        string[] lines = File.ReadAllLines(DevicesPath);
        Assert.Equal(TextFileDeviceRepository.HeaderLine, lines[0]);
        Assert.Equal("12345678|Router-01|192.168.1.1|online", lines[1]);
    }

    [Fact]
    [Trait("TestId", "IT-MGR-05")]
    public void UpdateDeviceStatus_ReadOnlyDevicesFile_ThrowsDataStoreExceptionAndKeepsData()
    {
        File.WriteAllLines(DevicesPath, new[] { "11111111|Router-01|10.0.0.1|online" });
        File.SetAttributes(DevicesPath, FileAttributes.ReadOnly);

        Assert.Throws<DataStoreException>(() =>
            StartApplication().UpdateDeviceStatus("11111111", DeviceStatus.Offline));

        Assert.Contains("11111111|Router-01|10.0.0.1|online", File.ReadAllText(DevicesPath));
        Assert.False(File.Exists(LogPath)); // nothing changed, so nothing is logged
    }

    [Fact]
    [Trait("TestId", "IT-MGR-06")]
    public void AddDevice_DuplicateIpSavedByAnotherInstance_IsDetected()
    {
        DeviceManager first = StartApplication();
        DeviceManager second = StartApplication();
        first.AddDevice("11111111", "Router-01", "10.0.0.1");

        OperationResult result = second.AddDevice("22222222", "Router-02", "10.0.0.1");

        Assert.False(result.Success);
    }

    [Fact]
    [Trait("TestId", "IT-MGR-07")]
    public void AddAndUpdate_ActivityLogReadOnly_ChangesAreSavedWithWarning()
    {
        File.WriteAllText(LogPath, string.Empty);
        File.SetAttributes(LogPath, FileAttributes.ReadOnly);
        DeviceManager manager = StartApplication();

        OperationResult added = manager.AddDevice("12345678", "Router-01", "10.0.0.1");
        OperationResult updated = manager.UpdateDeviceStatus("12345678", DeviceStatus.Offline);

        _output.WriteLine(added.Message);
        _output.WriteLine(updated.Message);
        Assert.True(added.Success);
        Assert.True(updated.Success);
        Assert.Contains("activity log could not be updated", added.Message);
        Assert.Contains("activity log could not be updated", updated.Message);
        Assert.Contains("12345678|Router-01|10.0.0.1|offline", File.ReadAllText(DevicesPath));
        Assert.Equal(string.Empty, File.ReadAllText(LogPath));
    }

    [Fact]
    [Trait("TestId", "IT-PERF-01")]
    public void LoadSaveAddAndUpdate_TenThousandDevices_CompleteQuickly()
    {
        const int deviceCount = 10_000;
        var devices = new List<Device>();
        for (int i = 0; i < deviceCount; i++)
        {
            // 10.x.y.z addresses built from i so every IP is unique.
            string ip = $"10.{(i / 65536) % 256}.{(i / 256) % 256}.{i % 256}";
            devices.Add(TestData.MakeDevice((20_000_000 + i).ToString(), "Device-" + i, ip));
        }

        var repository = new TextFileDeviceRepository(DevicesPath);
        var stopwatch = Stopwatch.StartNew();
        repository.SaveAll(devices);
        long saveMs = stopwatch.ElapsedMilliseconds;

        stopwatch.Restart();
        IReadOnlyList<Device> loaded = repository.LoadAll();
        long loadMs = stopwatch.ElapsedMilliseconds;

        DeviceManager manager = StartApplication();
        stopwatch.Restart();
        OperationResult added = manager.AddDevice("12345678", "New-Device", "192.168.200.1");
        long addMs = stopwatch.ElapsedMilliseconds;

        stopwatch.Restart();
        OperationResult updated = manager.UpdateDeviceStatus("20005000", DeviceStatus.Offline);
        long updateMs = stopwatch.ElapsedMilliseconds;

        long fileBytes = new FileInfo(DevicesPath).Length;
        _output.WriteLine($"Devices: {deviceCount}, file size: {fileBytes} bytes");
        _output.WriteLine(
            $"SaveAll: {saveMs} ms, LoadAll: {loadMs} ms, AddDevice: {addMs} ms, UpdateDeviceStatus: {updateMs} ms");

        Assert.Equal(deviceCount, loaded.Count);
        Assert.True(added.Success);
        Assert.True(updated.Success);
        // Generous limit: each operation should feel instant to a user (well under 2 seconds).
        Assert.True(addMs < 2000 && updateMs < 2000, "Operations on 10,000 devices took too long.");
    }
}
