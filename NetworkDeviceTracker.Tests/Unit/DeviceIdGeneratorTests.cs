using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.Tests.TestDoubles;
using NetworkDeviceTracker.Validation;
using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="DeviceIdGenerator"/>: ID format, range boundaries,
/// collision handling and the attempt limit.
/// </summary>
public sealed class DeviceIdGeneratorTests
{
    private readonly ITestOutputHelper _output;

    public DeviceIdGeneratorTests(ITestOutputHelper output)
    {
        _output = output;
    }

    [Fact]
    [Trait("TestId", "UT-GEN-01")]
    public void GenerateUniqueId_RealRandom_AlwaysReturnsEightDigitIdsInRange()
    {
        var generator = new DeviceIdGenerator(new Random(12345));
        var existing = new HashSet<string>();

        for (int i = 0; i < 1000; i++)
        {
            string id = generator.GenerateUniqueId(existing);
            Assert.True(InputValidator.IsValidDeviceId(id), $"'{id}' is not 8 digits");
            Assert.True(existing.Add(id), $"'{id}' was generated twice");
        }

        _output.WriteLine($"Generated {existing.Count} unique IDs, e.g. {existing.First()}");
    }

    [Theory]
    [Trait("TestId", "UT-GEN-02")]
    [InlineData(10_000_000, "10000000")] // lowest possible ID
    [InlineData(99_999_999, "99999999")] // highest possible ID
    public void GenerateUniqueId_RangeBoundaries_ProduceEightDigits(int randomValue, string expected)
    {
        var generator = new DeviceIdGenerator(new FakeRandom(randomValue));

        string id = generator.GenerateUniqueId(new HashSet<string>());

        Assert.Equal(expected, id);
    }

    [Fact]
    [Trait("TestId", "UT-GEN-03")]
    public void GenerateUniqueId_RequestsRangeWithExclusiveUpperBound()
    {
        var fake = new FakeRandom(55_555_555);
        var generator = new DeviceIdGenerator(fake);

        generator.GenerateUniqueId(new HashSet<string>());

        // Random.Next excludes its upper bound, so 100,000,000 is needed to allow 99,999,999.
        Assert.Equal((10_000_000, 100_000_000), fake.Calls.Single());
    }

    [Fact]
    [Trait("TestId", "UT-GEN-04")]
    public void GenerateUniqueId_Collision_TriesAgainUntilUnused()
    {
        var fake = new FakeRandom(12_345_678, 12_345_678, 23_456_789);
        var generator = new DeviceIdGenerator(fake);

        string id = generator.GenerateUniqueId(new HashSet<string> { "12345678" });

        _output.WriteLine($"Attempts: {fake.Calls.Count}, result: {id}");
        Assert.Equal("23456789", id);
        Assert.Equal(3, fake.Calls.Count);
    }

    [Fact]
    [Trait("TestId", "UT-GEN-05")]
    public void GenerateUniqueId_EveryAttemptCollides_ThrowsAfterMaximumAttempts()
    {
        var fake = new FakeRandom(12_345_678);
        var generator = new DeviceIdGenerator(fake);

        Assert.Throws<InvalidOperationException>(() =>
            generator.GenerateUniqueId(new HashSet<string> { "12345678" }));
        Assert.Equal(DeviceIdGenerator.MaxAttempts, fake.Calls.Count);
    }
}
