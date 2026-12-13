pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: selector

    required property Theme theme

    required property var sessionList

    readonly property int currentIndex: picker.currentIndex

    Layout.alignment: Qt.AlignHCenter
    Layout.preferredHeight: selector.theme.height * 0.0666666667
    Layout.maximumHeight: Layout.preferredHeight
    implicitHeight: selector.theme.baseFont.pointSize
    implicitWidth: parent.width / 2

    component Fade: NumberAnimation {
        property: "opacity"
        to: 1 - from
        duration: selector.theme.animationDuration
        easing.type: selector.theme.animationEasing
    }

    ButtonArea {
        id: trigger
        theme: selector.theme
        width: parent.width
        height: selector.theme.baseFont.pointSize * 3
        normalColor: selector.theme.settings.EnvironmentButtonTextColor
        hoverColor: Qt.lighter(selector.theme.settings.HoverEnvironmentButtonTextColor, 1.15)
        pressedColor: Qt.darker(selector.theme.settings.HoverEnvironmentButtonTextColor, 1.2)
        onActivated: menu.visible ? menu.close() : menu.open()

        Text {
            id: label
            anchors.centerIn: parent
            text: "Environment (" + picker.currentText + ")"
            color: trigger.tint
            font.pointSize: selector.theme.baseFont.pointSize * 0.9
            font.family: selector.theme.baseFont.family
        }
    }

    ComboBox {
        id: picker
        visible: false
        model: selector.sessionList
        currentIndex: model.lastIndex
        textRole: "name"

        popup: Popup {
            id: menu
            implicitHeight: sessions.implicitHeight
            width: selector.width
            y: trigger.height - 1
            x: (label.width - width) / 2
            padding: 12

            onOpened: {
                const index = picker.currentIndex;
                if (index >= 0)
                    sessions.positionViewAtIndex(index, ListView.Contain);
            }

            background: Rectangle {
                radius: 12
                color: selector.theme.settings.DropdownBackgroundColor
            }

            contentItem: ListView {
                id: sessions
                implicitHeight: contentHeight + 20
                clip: true
                model: selector.sessionList
                currentIndex: picker.currentIndex
                ScrollIndicator.vertical: ScrollIndicator {}

                delegate: Rectangle {
                    id: option
                    required property int index
                    required property string name

                    x: menu.padding
                    width: sessions.width - menu.padding * 2
                    height: title.implicitHeight + menu.padding
                    radius: 4
                    color: {
                        if (ListView.isCurrentItem)
                            return selector.theme.settings.DropdownSelectedBackgroundColor;
                        return "transparent";
                    }

                    Text {
                        id: title
                        anchors.centerIn: parent
                        text: option.name
                        font.pointSize: selector.theme.baseFont.pointSize * 0.8
                        font.family: selector.theme.baseFont.family
                        font.weight: Font.Normal
                        color: selector.theme.settings.DropdownTextColor
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            picker.currentIndex = option.index;
                            menu.close();
                        }
                    }
                }
            }

            enter: Transition {
                Fade {
                    from: 0
                }
            }
            exit: Transition {
                Fade {
                    from: 1
                }
            }
        }
    }
}
