using System.Diagnostics;
using System.Reflection;
using Avalonia;
using Avalonia.Threading;

namespace IconParkGallery.Tests.Workspace;

public class StartupConfigurationTests
{
    [Fact]
    public async Task Fresh_configuration_does_not_create_dispatcher()
    {
        if (Environment.GetEnvironmentVariable("ICONPARK_STARTUP_CHILD") == "1")
        {
            Dispatcher.FromThread(Thread.CurrentThread).ShouldBeNull();
            if (Environment.GetEnvironmentVariable("ICONPARK_STARTUP_NEGATIVE") == "1")
                _ = new AvaloniaObject();
            var configuration = IconParkGalleryModule.CreateConfiguration();
            configuration.Routes.Routes.Count.ShouldBe(41);
            Dispatcher.FromThread(Thread.CurrentThread).ShouldBeNull();
            return;
        }

        var positive = await RunChild(false);
        positive.ExitCode.ShouldBe(0, positive.Output);
        var negative = await RunChild(true);
        negative.ExitCode.ShouldNotBe(0, "Creating AvaloniaObject must make the probe fail");
        negative.Output.ShouldContain("should be null");
    }

    private static async Task<(int ExitCode, string Output)> RunChild(bool negative)
    {
        var start = new ProcessStartInfo("dotnet")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false
        };
        foreach (var argument in new[] { "exec", typeof(StartupConfigurationTests).Assembly.Location,
                     "-method", "IconParkGallery.Tests.Workspace.StartupConfigurationTests.Fresh_configuration_does_not_create_dispatcher", "-noColor" })
            start.ArgumentList.Add(argument);
        start.Environment["ICONPARK_STARTUP_CHILD"] = "1";
        start.Environment["ICONPARK_STARTUP_NEGATIVE"] = negative ? "1" : "0";
        using var process = Process.Start(start)!;
        var stdout = process.StandardOutput.ReadToEndAsync();
        var stderr = process.StandardError.ReadToEndAsync();
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(45));
        try { await process.WaitForExitAsync(timeout.Token); }
        catch { process.Kill(entireProcessTree: true); throw; }
        return (process.ExitCode, await stdout + await stderr);
    }
}
