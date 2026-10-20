using AtomUI.Toolkits.GalleryBase.Navigation;
using AtomUI.Toolkits.GalleryBase.Shell;
using AtomUI.Desktop.Controls;
using Avalonia.Headless.XUnit;
using Avalonia.Threading;
using Avalonia.VisualTree;
using IconParkGallery.Features.Overview;
using IconParkGallery.Features.IconCatalog;
using IconParkGallery.Workspace.ViewModels;
using IconParkGallery.Workspace.Views;
using ReactiveUI;

namespace IconParkGallery.Tests.Workspace;

public class WorkspaceShellTests
{
    [AvaloniaFact]
    public void Workspace_And_Navigation_Inherit_GalleryBase_ViewModels()
    {
        using var workspace = new WorkspaceWindowViewModel();

        workspace.ShouldBeAssignableTo<GalleryWorkspaceViewModel>();
        workspace.IconParkNavigation.ShouldBeAssignableTo<GalleryNavigationViewModel>();
        workspace.IconParkNavigation.HostScreen.ShouldBeSameAs(workspace);
        workspace.IconParkNavigation.CanNavigateTo("Overview").ShouldBeTrue();
    }

    [AvaloniaFact]
    public void Navigation_Command_Activates_Icons_Route()
    {
        using var workspace = new WorkspaceWindowViewModel();

        workspace.IconParkNavigation.NavigateToCommand.Execute("Edit").Subscribe();

        workspace.Router.GetCurrentViewModel()
                 .ShouldBeOfType<IconCatalogPageViewModel>();
    }

    [AvaloniaFact]
    public void Navigation_View_Adapts_The_Product_Menu()
    {
        global::IconParkGallery.Tests.AvaloniaTestApp.EnsureInitialized();
        using var workspace = new WorkspaceWindowViewModel();
        var navigation = new IconParkNavigation
        {
            ViewModel = workspace.IconParkNavigation
        };

        navigation.ShouldBeAssignableTo<IGallerySidebarNavMenuHost>();
        var host = (IGallerySidebarNavMenuHost)navigation;
        host.SidebarNavMenu.Items.Count.ShouldBe(3);
        host.SidebarNavMenu.Items[0].ShouldBeOfType<NavMenuNode>()
            .ItemKey!.Value.Value.ShouldBe("Overview");
    }

    [AvaloniaFact]
    public void Workspace_Window_Hosts_Exactly_One_Gallery_Shell_And_Activates_Icons()
    {
        global::IconParkGallery.Tests.AvaloniaTestApp.EnsureInitialized();
        var window = new WorkspaceWindow();
        window.Show();
        Dispatcher.UIThread.RunJobs();
        try
        {
            window.GetVisualDescendants().OfType<GalleryShellView>().Count().ShouldBe(1);
            window.ViewModel.ShouldNotBeNull();
            window.ViewModel!.Router.GetCurrentViewModel()
                  .ShouldBeOfType<OverviewViewModel>();
        }
        finally
        {
            window.Close();
            Dispatcher.UIThread.RunJobs();
        }
    }

}
