using AtomUI.Controls;
using AtomUI.Desktop.Controls;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.Primitives;
using Avalonia.Headless.XUnit;
using Avalonia.Input;
using Avalonia.Input.Platform;
using Avalonia.Interactivity;
using Avalonia.Threading;
using Avalonia.VisualTree;
using IconParkGallery.Controls;
using IconParkGallery.Models;
using IconParkGallery.Features.IconCatalog;
using IconParkGallery.Workspace.ViewModels;

using ReactiveUI;

namespace IconParkGallery.Tests.Controls;

public class IconCopyTests
{
    [AvaloniaFact]
    public void Icon_Click_Copies_Name_And_Shows_Success_Feedback()
    {
        global::IconParkGallery.Tests.AvaloniaTestApp.EnsureInitialized();
        using var workspace = new WorkspaceWindowViewModel();
        var page = new IconCatalogPage
        {
            ViewModel = new IconCatalogPageViewModel(workspace, "Abstract")
        };

        ShowInWindow(page, window =>
        {
            var item = WaitForVisual<IconInfoItem>(page);

            item.RaiseEvent(new RoutedEventArgs(IconInfoItem.ClickedEvent, item));

            WaitForClipboardText(item, item.IconName);
            var manager = WaitForVisual<WindowMessageManager>(window);
            manager.MaxItems.ShouldBe(1);
            var message = WaitForVisual<MessageCard>(manager);
            message.MessageType.ShouldBe(MessageType.Success);
            message.Message.ShouldContain(item.IconName);
        });
    }

    private static void ShowInWindow(Avalonia.Controls.Control content, Action<Avalonia.Controls.Window> assertion)
    {
        var visualLayerManager = new VisualLayerManager
        {
            EnableAdornerLayer = true,
            Child = content
        };
        var window = new Avalonia.Controls.Window
        {
            Width = 1000,
            Height = 700,
            Content = visualLayerManager
        };
        window.Show();
        Dispatcher.UIThread.RunJobs();
        try
        {
            assertion(window);
        }
        finally
        {
            window.Close();
            Dispatcher.UIThread.RunJobs();
        }
    }

    private static T WaitForVisual<T>(Visual root)
        where T : Visual
    {
        for (var attempt = 0; attempt < 40; attempt++)
        {
            Dispatcher.UIThread.RunJobs();
            var visual = root.GetVisualDescendants().OfType<T>().FirstOrDefault();
            if (visual is not null)
            {
                return visual;
            }
            Thread.Sleep(10);
        }

        var visualTypes = string.Join(
            ", ",
            root.GetVisualDescendants().Select(visual => visual.GetType().FullName));
        throw new InvalidOperationException(
            $"No visual of type {typeof(T).FullName}. Visual tree: {visualTypes}");
    }

    private static void WaitForClipboardText(Avalonia.Controls.Control control, string expectedText)
    {
        var clipboard = TopLevel.GetTopLevel(control)?.Clipboard
                        ?? throw new InvalidOperationException("Headless clipboard is unavailable.");
        string? actualText = null;
        for (var attempt = 0; attempt < 40; attempt++)
        {
            Dispatcher.UIThread.RunJobs();
            using var data = clipboard.TryGetInProcessDataAsync().GetAwaiter().GetResult();
            actualText = data is null
                ? null
                : data.TryGetValueAsync(DataFormat.Text).GetAwaiter().GetResult();
            if (actualText == expectedText)
            {
                return;
            }
            Thread.Sleep(10);
        }

        actualText.ShouldBe(expectedText);
    }

    private sealed class TestScreen : ReactiveObject, IScreen
    {
        public RoutingState Router { get; } = new();
    }
}
