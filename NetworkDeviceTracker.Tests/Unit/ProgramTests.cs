using Xunit.Abstractions;

namespace NetworkDeviceTracker.Tests.Unit;

/// <summary>
/// Stage 1 (unit) tests for <see cref="Program.ResolveDataDirectory"/>: choosing where the data
/// files are kept.
/// </summary>
public sealed class ProgramTests
{
    private readonly ITestOutputHelper _output;

    public ProgramTests(ITestOutputHelper output)
    {
        _output = output;
    }

    [Fact]
    [Trait("TestId", "UT-PRG-01")]
    public void ResolveDataDirectory_DataDirArgument_IsUsed()
    {
        string folder = Path.Combine(Path.GetTempPath(), "ndt-data");

        string resolved = Program.ResolveDataDirectory(new[] { "--data-dir", folder });

        Assert.Equal(Path.GetFullPath(folder), resolved);
    }

    [Theory]
    [Trait("TestId", "UT-PRG-02")]
    [InlineData(new object[] { new[] { "--data-dir" } })]
    [InlineData(new object[] { new[] { "--data-dir", "  " } })]
    public void ResolveDataDirectory_DataDirWithoutFolder_Throws(string[] args)
    {
        Assert.Throws<ArgumentException>(() => Program.ResolveDataDirectory(args));
    }

    [Theory]
    [Trait("TestId", "UT-PRG-04")]
    [InlineData(new object[] { new[] { "--datadir", "C:\\temp" } })]
    [InlineData(new object[] { new[] { "--data-dir=C:\\temp" } })]
    [InlineData(new object[] { new[] { "--data-dir", "C:\\temp", "--extra" } })]
    public void ResolveDataDirectory_UnknownOption_Throws(string[] args)
    {
        var exception = Assert.Throws<ArgumentException>(() => Program.ResolveDataDirectory(args));

        _output.WriteLine($"Args [{string.Join(" ", args)}] -> {exception.GetType().Name}: {exception.Message}");
    }

    [Fact]
    [Trait("TestId", "UT-PRG-03")]
    public void ResolveDataDirectory_NoArgumentsAndNoProjectFile_UsesDataFolderNextToProgram()
    {
        string resolved = Program.ResolveDataDirectory(Array.Empty<string>());

        // Run from the test project's bin folder there is no NetworkDeviceTracker.csproj above it,
        // so the fallback (a Data folder next to the program) is used.
        Assert.Equal(Path.Combine(AppContext.BaseDirectory, Program.DataFolderName), resolved);
    }
}
