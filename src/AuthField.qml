import QtQuick 2.15
import Qt5Compat.GraphicalEffects

Item {
    id: field

    required property Theme theme

    required property string placeholder
    property alias input: editor

    width: parent.width
    implicitHeight: field.theme.baseFont.pointSize * 4.5

    Rectangle {
        anchors.centerIn: parent
        width: parent.width
        height: field.theme.baseFont.pointSize * 3
        radius: 24
        color: field.theme.settings.InputFieldBackgroundColor

        layer.enabled: true
        layer.effect: DropShadow {
            verticalOffset: 2
            radius: 8
            samples: 16
            color: Qt.rgba(0, 0, 0, 0.15)
        }

        TextInput {
            id: editor
            anchors.fill: parent
            anchors.leftMargin: 8
            anchors.rightMargin: 8
            horizontalAlignment: TextInput.AlignHCenter
            verticalAlignment: TextInput.AlignVCenter
            font.pointSize: field.theme.baseFont.pointSize
            font.family: field.theme.baseFont.family
            font.weight: Font.Bold
            color: field.theme.settings.InputFieldTextColor
            selectByMouse: true

            Text {
                anchors.centerIn: parent
                text: field.placeholder
                color: field.theme.settings.PlaceholderTextColor
                font: editor.font
                visible: editor.text === ""
            }
        }
    }
}
