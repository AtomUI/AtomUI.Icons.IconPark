using AtomUI.Toolkits.GalleryBase.Navigation;
using ReactiveUI;

namespace IconParkGallery.Workspace.ViewModels;

public sealed class IconParkNavigationViewModel : GalleryNavigationViewModel
{
    public WorkspaceWindowViewModel Workspace => (WorkspaceWindowViewModel)HostScreen;

    public IconParkNavigationViewModel(IScreen hostScreen)
        : base(hostScreen, IconParkGalleryModule.GetConfiguration())
    {
    }
}
