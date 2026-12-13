import QtQuick
import QtQuick.Layouts
import Qt5Compat.GraphicalEffects

Item {
    id: button

    required property Theme theme

    required property url icon
    required property string text
    signal activated

    Layout.alignment: Qt.AlignCenter
    implicitWidth: Math.round(button.theme.baseFont.pointSize * 4.5)
    implicitHeight: implicitWidth + label.implicitHeight + controls.spacing

    Keys.onReturnPressed: activated()
    Keys.onEnterPressed: activated()

    Column {
        id: controls
        anchors.centerIn: parent
        spacing: 8

        ButtonArea {
            id: area
            theme: button.theme
            anchors.horizontalCenter: parent.horizontalCenter
            width: button.implicitWidth
            height: width
            normalColor: button.theme.settings.SystemButtonsIconsColor
            hoverColor: button.theme.settings.HoverSystemButtonsIconsColor
            onActivated: button.activated()

            Image {
                anchors.centerIn: parent
                width: parent.width * 0.7
                height: width
                sourceSize.width: width * 2
                sourceSize.height: height * 2
                source: button.icon
                fillMode: Image.PreserveAspectFit
                antialiasing: true
                mipmap: true

                ColorOverlay {
                    anchors.fill: parent
                    source: parent
                    color: area.tint
                }
            }
        }

        Text {
            id: label
            anchors.horizontalCenter: parent.horizontalCenter
            width: button.implicitWidth + 20
            text: button.text
            color: area.tint
            font.pointSize: button.theme.baseFont.pointSize * 0.9
            font.family: button.theme.baseFont.family
            font.weight: Font.Normal
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
        }
    }
}
