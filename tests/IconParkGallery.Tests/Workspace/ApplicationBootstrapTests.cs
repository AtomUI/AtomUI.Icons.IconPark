using Avalonia.Headless.XUnit;
using IconParkGallery.Models;
using AtomUI.Toolkits.GalleryBase.Configuration;
namespace IconParkGallery.Tests.Workspace;
public class ApplicationBootstrapTests
{
    [AvaloniaFact]
    public void Categories_are_pure_metadata_and_configuration_is_deferred()
    {
        IconCategoryCatalog.Categories.Count.ShouldBe(39);
        var configuration = IconParkGalleryModule.CreateConfiguration();
        configuration.Routes.Routes.Count.ShouldBe(41);
        configuration.DefaultRoute.Value.ShouldBe("Overview");
        configuration.NavigationNodes[2].Children.ShouldAllBe(node => node.Icon is Delegate);
    }
}
