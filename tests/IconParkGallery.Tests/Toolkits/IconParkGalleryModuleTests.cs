using Avalonia.Headless.XUnit;
using AtomUI.Toolkits.GalleryBase.Configuration;
namespace IconParkGallery.Tests.Toolkits;
public class RouteValidationTests
{
    [AvaloniaFact]
    public void Invalid_Default_Route_Fails_Deterministically()
    {
        var options = new GalleryBaseOptions();
        IconParkGalleryModule.Configure(options);
        options.Navigation.DefaultRoute = "Missing";

        var exception = Should.Throw<GalleryConfigurationException>(
            () => options.BuildConfiguration());

        exception.Message.ShouldBe(
            "Gallery navigation DefaultRoute 'Missing' does not exist in navigation nodes.");
    }
}
