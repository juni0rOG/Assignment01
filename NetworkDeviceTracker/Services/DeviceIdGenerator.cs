using System.Globalization;

namespace NetworkDeviceTracker.Services;

/// <summary>
/// Generates random, unique 8-digit device IDs (10000000 to 99999999).
/// The <see cref="Random"/> object is supplied from outside so tests can use a predictable one.
/// </summary>
public sealed class DeviceIdGenerator
{
    /// <summary>The smallest 8-digit number.</summary>
    public const int MinimumId = 10_000_000;

    /// <summary>
    /// One more than the largest 8-digit number. Random.Next never returns its upper bound,
    /// so this value allows 99,999,999 to be generated.
    /// </summary>
    public const int MaximumIdExclusive = 100_000_000;

    /// <summary>Safety limit so the loop can never run forever.</summary>
    public const int MaxAttempts = 1000;

    private readonly Random _random;

    /// <summary>Creates a generator that uses the given source of random numbers.</summary>
    public DeviceIdGenerator(Random random)
    {
        _random = random ?? throw new ArgumentNullException(nameof(random));
    }

    /// <summary>
    /// Returns a new 8-digit ID that is not in <paramref name="existingIds"/>.
    /// </summary>
    /// <param name="existingIds">The IDs already in use.</param>
    /// <exception cref="InvalidOperationException">
    /// No unused ID was found within <see cref="MaxAttempts"/> tries.
    /// </exception>
    public string GenerateUniqueId(ICollection<string> existingIds)
    {
        for (int attempt = 1; attempt <= MaxAttempts; attempt++)
        {
            int number = _random.Next(MinimumId, MaximumIdExclusive);
            string candidate = number.ToString(CultureInfo.InvariantCulture);

            if (!existingIds.Contains(candidate))
            {
                return candidate;
            }
        }

        throw new InvalidOperationException(
            $"Could not generate a unique device ID after {MaxAttempts} attempts.");
    }
}
