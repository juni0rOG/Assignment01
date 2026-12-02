using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.Tests.TestDoubles;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="DeviceManager"/>, isolated from the disk by
/// <see cref="InMemoryDeviceRepository"/>: the add, update, view and search business rules.
/// </summary>
public class DeviceManagerTests
{
    private readonly ITestOutputHelper _output;
    private readonly InMemoryDeviceRepository _repository = new InMemoryDeviceRepository();

    public DeviceManagerTests(ITestOutputHelper output)
    {
        _output = output;
    }

    private static Device MakeDevice(string id, string name, string ip, DeviceStatus status = DeviceStatus.Online)
    {
        Ipv4Address.TryParse(ip, out Ipv4Address? address, out _);
        return new Device(id, name, address!, status);
    }

    private DeviceManager CreateManager(params int[] randomValues)
    {
        Random random = randomValues.Length == 0 ? new Random(1) : new FakeRandom(randomValues);
        return new DeviceManager(_repository, new DeviceIdGenerator(random));
    }

    [Fact]
    [Trait("TestId", "UT-MGR-01")]
    public void GenerateNewDeviceId_SkipsIdsAlreadyStored()
    {
        _repository.Seed(MakeDevice("12345678", "Router-01", "10.0.0.1"));
        DeviceManager manager = CreateManager(12_345_678, 87_654_321);

        string id = manager.GenerateNewDeviceId();

        Assert.Equal("87654321", id);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-02")]
    public void AddDevice_ValidDetails_SavesDeviceWithStatusOnline()
    {
        DeviceManager manager = CreateManager();

        OperationResult result = manager.AddDevice("12345678", "Router-01", "192.168.1.1");

        _output.WriteLine(result.Message);
        Assert.True(result.Success);
        Assert.Equal(1, _repository.SaveCount);
        Assert.Equal("12345678|Router-01|192.168.1.1|online", _repository.Records.Single());
        Assert.Equal(DeviceStatus.Online, result.Device!.Status);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-03")]
    public void AddDevice_DuplicateIp_IsRejectedAndNamesTheExistingDevice()
    {
        _repository.Seed(MakeDevice("12345678", "Router-01", "192.168.1.1"));
        DeviceManager manager = CreateManager();

        OperationResult result = manager.AddDevice("87654321", "Switch-02", "192.168.1.1");

        _output.WriteLine(result.Message);
        Assert.False(result.Success);
        Assert.Contains("12345678", result.Message);
        Assert.Contains("Router-01", result.Message);
        Assert.Equal(0, _repository.SaveCount);
        Assert.Single(_repository.Records);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-04")]
    public void AddDevice_DuplicateIpWithSurroundingSpaces_IsStillRejected()
    {
        _repository.Seed(MakeDevice("12345678", "Router-01", "192.168.1.1"));
        DeviceManager manager = CreateManager();

        OperationResult result = manager.AddDevice("87654321", "Switch-02", "  192.168.1.1 ");

        Assert.False(result.Success);
        Assert.Equal(0, _repository.SaveCount);
    }

    [Theory]
    [Trait("TestId", "UT-MGR-05")]
    [InlineData("12345678", "Router-01", "192.168.1.256")]
    [InlineData("12345678", "Router-01", "192.168.1")]
    [InlineData("12345678", "", "192.168.1.1")]
    [InlineData("12345678", "Bad|Name", "192.168.1.1")]
    [InlineData("1234", "Router-01", "192.168.1.1")]
    public void AddDevice_InvalidDetails_IsRejectedWithoutSaving(string id, string name, string ip)
    {
        DeviceManager manager = CreateManager();

        OperationResult result = manager.AddDevice(id, name, ip);

        _output.WriteLine($"({id}, '{name}', {ip}) -> {result.Message}");
        Assert.False(result.Success);
        Assert.Equal(0, _repository.SaveCount);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-06")]
    public void AddDevice_IdAlreadyStored_IsRejected()
    {
        _repository.Seed(MakeDevice("12345678", "Router-01", "192.168.1.1"));
        DeviceManager manager = CreateManager();

        OperationResult result = manager.AddDevice("12345678", "Switch-02", "192.168.1.2");

        Assert.False(result.Success);
        Assert.Equal(0, _repository.SaveCount);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-07")]
    public void UpdateDeviceStatus_ExistingDevice_ChangesOnlyThatRecord()
    {
        _repository.Seed(
            MakeDevice("11111111", "Router-01", "10.0.0.1"),
            MakeDevice("22222222", "Switch-02", "10.0.0.2"),
            MakeDevice("33333333", "Printer-03", "10.0.0.3"));
        DeviceManager manager = CreateManager();

        OperationResult result = manager.UpdateDeviceStatus("22222222", DeviceStatus.Maintenance);

        _output.WriteLine(result.Message);
        Assert.True(result.Success);
        Assert.Equal(new[]
        {
            "11111111|Router-01|10.0.0.1|online",
            "22222222|Switch-02|10.0.0.2|maintenance",
            "33333333|Printer-03|10.0.0.3|online",
        }, _repository.Records);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-08")]
    public void UpdateDeviceStatus_UnknownId_ReportsNotFoundWithoutSaving()
    {
        _repository.Seed(MakeDevice("11111111", "Router-01", "10.0.0.1"));
        DeviceManager manager = CreateManager();

        OperationResult result = manager.UpdateDeviceStatus("99999999", DeviceStatus.Offline);

        _output.WriteLine(result.Message);
        Assert.False(result.Success);
        Assert.Contains("not found", result.Message, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(0, _repository.SaveCount);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-09")]
    public void UpdateDeviceStatus_SameStatus_ReportsNoChangeWithoutSaving()
    {
        _repository.Seed(MakeDevice("11111111", "Router-01", "10.0.0.1", DeviceStatus.Offline));
        DeviceManager manager = CreateManager();

        OperationResult result = manager.UpdateDeviceStatus("11111111", DeviceStatus.Offline);

        _output.WriteLine(result.Message);
        Assert.False(result.Success);
        Assert.Contains("no change", result.Message, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(0, _repository.SaveCount);
    }

    [Theory]
    [Trait("TestId", "UT-MGR-10")]
    [InlineData("1234567")]
    [InlineData("abcdefgh")]
    [InlineData("")]
    public void UpdateDeviceStatus_BadIdFormat_IsRejected(string id)
    {
        DeviceManager manager = CreateManager();

        OperationResult result = manager.UpdateDeviceStatus(id, DeviceStatus.Offline);

        Assert.False(result.Success);
        Assert.Contains("8 digits", result.Message);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-11")]
    public void GetAllDevices_SortsByNumericIpNotText()
    {
        _repository.Seed(
            MakeDevice("11111111", "A", "10.0.0.10"),
            MakeDevice("22222222", "B", "128.0.0.1"),
            MakeDevice("33333333", "C", "10.0.0.2"),
            MakeDevice("44444444", "D", "127.255.255.255"));
        DeviceManager manager = CreateManager();

        IReadOnlyList<Device> devices = manager.GetAllDevices();

        string order = string.Join(", ", devices.Select(d => d.IpAddress.ToString()));
        _output.WriteLine(order);
        Assert.Equal("10.0.0.2, 10.0.0.10, 127.255.255.255, 128.0.0.1", order);
    }

    [Theory]
    [Trait("TestId", "UT-MGR-12")]
    [InlineData("router", 2)]
    [InlineData("SWITCH", 1)]
    [InlineData("192.168.1.", 2)]
    [InlineData("10.0", 1)]
    [InlineData("nothing-matches", 0)]
    public void SearchDevices_MatchesNameOrIpIgnoringCase(string term, int expectedCount)
    {
        _repository.Seed(
            MakeDevice("11111111", "Router-01", "192.168.1.1"),
            MakeDevice("22222222", "Core-Router", "192.168.1.2"),
            MakeDevice("33333333", "Switch-03", "10.0.0.3"));
        DeviceManager manager = CreateManager();

        IReadOnlyList<Device> found = manager.SearchDevices(term);

        _output.WriteLine($"'{term}' -> {found.Count} match(es)");
        Assert.Equal(expectedCount, found.Count);
    }

    [Fact]
    [Trait("TestId", "UT-MGR-13")]
    public void FindById_ReturnsDeviceOrNull()
    {
        _repository.Seed(MakeDevice("11111111", "Router-01", "10.0.0.1"));
        DeviceManager manager = CreateManager();

        Assert.Equal("Router-01", manager.FindById("11111111")!.Name);
        Assert.Null(manager.FindById("22222222"));
    }

    [Fact]
    [Trait("TestId", "UT-MGR-14")]
    public void IsIpAddressInUse_ReportsOwningDevice()
    {
        _repository.Seed(MakeDevice("11111111", "Router-01", "10.0.0.1"));
        DeviceManager manager = CreateManager();
        Ipv4Address.TryParse("10.0.0.1", out Ipv4Address? used, out _);
        Ipv4Address.TryParse("10.0.0.2", out Ipv4Address? free, out _);

        Assert.True(manager.IsIpAddressInUse(used!, out Device? owner));
        Assert.Equal("11111111", owner!.Id);
        Assert.False(manager.IsIpAddressInUse(free!, out Device? none));
        Assert.Null(none);
    }
}
