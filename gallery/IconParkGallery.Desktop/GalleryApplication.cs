using AtomUI;
using IconParkGallery.Workspace.Views;
using Window = Avalonia.Controls.Window;
namespace IconParkGallery.Desktop;
public partial class GalleryApplication : BaseGalleryApplication
{
    public GalleryApplication() { Name = "IconPark Icons Gallery"; }
    public static void Configure(IAtomUIBuilder builder)
    {
        ConfigureCore(builder);
        builder.UseMainWindow(static _ => Task.FromResult<Window>(new WorkspaceWindow()));
    }
}
