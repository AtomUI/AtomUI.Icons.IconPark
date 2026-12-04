using AtomUI;
using AtomUI.Desktop.Controls;
using AtomUI.Desktop.Controls.Themes.AntDesign;
using AtomUI.DesignLanguages.AntDesign;
using AtomUI.Fonts.AlibabaSans;
using AtomUI.Toolkits.GalleryBase;
using Avalonia;
using Avalonia.Headless;
using ReactiveUI.Avalonia;

[assembly: AvaloniaTestApplication(typeof(IconParkGallery.Tests.TestAppBuilder))]
[assembly: CollectionBehavior(DisableTestParallelization = true)]

namespace IconParkGallery.Tests;

internal static class AvaloniaTestApp
{
    private static int _initialized;

    public static void EnsureInitialized()
    {
        if (Application.Current is not null) return;
        if (Interlocked.CompareExchange(ref _initialized, 1, 0) != 0)
        {
            return;
        }

        try
        {
            TestAppBuilder.BuildAvaloniaApp().SetupWithoutStarting();
        }
        catch
        {
            Volatile.Write(ref _initialized, 0);
            throw;
        }
    }
}

public static class TestAppBuilder
{
    public static AppBuilder BuildAvaloniaApp()
    {
        return AppBuilder.Configure<TestApplication>()
                         .UseHeadless(new AvaloniaHeadlessPlatformOptions())
                         .UseReactiveUI(build =>
                             build.ConfigureViewLocator(locator =>
                                 global::IconParkGallery.IconParkGalleryModule.RegisterViews(locator)))
                         .WithFontAlibabaSans()
                         .UseAtomUI(builder =>
                         {
                             BaseGalleryApplication.ConfigureCore(builder);
                             builder.UseAntDesign(language =>
                             {
                                 language.AddDesktopControls();
                                 language.WithDefaultTheme(AntDesignThemes.DaybreakBlue);
                             });
                             builder.WithInitialDesignLanguage<AntDesignLanguage>();
                         });
    }
}

internal sealed partial class TestApplication : Application;
