using ReactiveUI;
using System.Reactive;
using IconParkGallery.Workspace.ViewModels;
using IconParkGallery.Models;

namespace IconParkGallery.Features.Overview;

public sealed class OverviewViewModel : ReactiveObject, IRoutableViewModel, IDisposable
{
    private const string IconParkPackageName = "AtomUI.Icons.IconPark";

    public const string ID = "Overview";

    public IScreen HostScreen { get; }

    public string UrlPathSegment => ID;

    public string PackageName => IconParkPackageName;

    public string DotNetCliInstallCommand =>
        $"dotnet add package {IconParkPackageName} --version {GalleryVersionInfo.Version}";

    public string PackageReferenceInstallCommand =>
        $"<PackageReference Include=\"{IconParkPackageName}\" Version=\"{GalleryVersionInfo.Version}\" />";

    public string PackageManagerInstallCommand =>
        $"Install-Package {IconParkPackageName} -Version {GalleryVersionInfo.Version}";

    public ReactiveCommand<Unit, Unit> BrowseIconsCommand { get; }

    public Uri UsageUri { get; } = new($"{GalleryProjectLinks.GitHub}#readme");

    public Uri NuGetUri { get; } = new(GalleryProjectLinks.NuGetPackage);

    public Uri GitHubUri { get; } = new(GalleryProjectLinks.GitHub);

    public OverviewViewModel(IScreen screen)
    {
        HostScreen = screen ?? throw new ArgumentNullException(nameof(screen));
        BrowseIconsCommand = ReactiveCommand.CreateFromObservable(() =>
            ((WorkspaceWindowViewModel)HostScreen).IconParkNavigation.NavigateToCommand.Execute("Abstract"));
    }
    public void Dispose() => BrowseIconsCommand.Dispose();
}
