using Avalonia.Headless.XUnit;
using IconParkGallery.Models;
namespace IconParkGallery.Tests.Repository;
public class IconParkCatalogContractTests
{
    [AvaloniaFact]
    public void Tags_search_and_batch_loading_remain_available()
    {
        using var repository = new IconMetaInfoRepository { Category = "Abstract", Filter = "平台" };
        repository.ActivatedIconInfos!.Select(info => info.Name).ShouldContain("ApiApp");
        repository.Category = "Edit";
        repository.Filter = null;
        repository.RefreshIconInfos();
        repository.ActivatedIconInfos!.Count().ShouldBe(96);
        repository.LoadMoreIconInfos();
        repository.ActivatedIconInfos!.Count().ShouldBe(192);
    }
}
