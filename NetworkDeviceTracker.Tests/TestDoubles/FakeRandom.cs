namespace NetworkDeviceTracker.Tests.TestDoubles;

/// <summary>
/// A predictable replacement for <see cref="Random"/>: Next(min, max) returns pre-set values in
/// order, so tests can force specific IDs, collisions and boundary values.
/// </summary>
public sealed class FakeRandom : Random
{
    private readonly Queue<int> _values;

    public FakeRandom(params int[] values)
    {
        _values = new Queue<int>(values);
    }

    /// <summary>The (minValue, maxValue) arguments of every call, so tests can check the range used.</summary>
    public List<(int MinValue, int MaxValue)> Calls { get; } = new List<(int MinValue, int MaxValue)>();

    public override int Next(int minValue, int maxValue)
    {
        Calls.Add((minValue, maxValue));
        if (_values.Count == 0)
        {
            throw new InvalidOperationException("FakeRandom has run out of values.");
        }

        // Repeat the last value forever once the queue has one item left (used to force endless collisions).
        return _values.Count == 1 ? _values.Peek() : _values.Dequeue();
    }
}
