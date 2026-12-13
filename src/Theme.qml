import QtQuick

QtObject {
    id: theme

    required property var settings
    required property font baseFont
    required property real height

    readonly property int animationDuration: {
        const duration = Number(theme.settings.AnimationDuration);
        return duration >= 0 ? Math.round(duration) : 80;
    }
    readonly property int animationEasing: {
        switch (theme.settings.AnimationEasing) {
        case "OutCubic":
            return Easing.OutCubic;
        case "OutBack":
            return Easing.OutBack;
        default:
            return Easing.OutQuart;
        }
    }
}
