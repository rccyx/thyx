import QtQuick

MouseArea {
    id: area

    required property Theme theme

    required property color normalColor
    required property color hoverColor
    property color pressedColor: Qt.darker(hoverColor, 1.2)
    property color tint: {
        if (pressed)
            return pressedColor;
        return containsMouse ? hoverColor : normalColor;
    }

    signal activated

    hoverEnabled: true
    cursorShape: Qt.PointingHandCursor
    onClicked: activated()
    Keys.onReturnPressed: activated()
    Keys.onEnterPressed: activated()

    Behavior on tint {
        ColorAnimation {
            duration: area.theme.animationDuration
            easing.type: area.theme.animationEasing
        }
    }
}
