using AtomUI.Theme.DesignTokens;
using AtomUI.Theme.Languages;
using Avalonia;

namespace IconParkGallery.Controls;

[ControlTokenRule]
internal sealed class IconGalleryTokenRule : IControlTokenRule<LanguageDesignToken, IconGalleryToken>
{
    public void Apply(in TokenEvaluationContext<LanguageDesignToken> context, ControlTokenTarget<IconGalleryToken> target)
    {
        var margin = target.Global.UniformlyMarginXS;
        target.Own.SearchInputMargin = new Thickness(0, margin, margin, margin);
        target.Own.GalleryIconSize = 48;
        target.Own.InfoItemSize = 150;
        target.Own.EmptyTitleFontSize = 18;
    }
}
