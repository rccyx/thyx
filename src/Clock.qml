import QtQuick
import QtQuick.Layouts

Item {
    id: clock

    required property Theme theme

    Layout.alignment: Qt.AlignHCenter | Qt.AlignBottom
    Layout.preferredHeight: clock.theme.height / 4
    implicitWidth: parent.width / 2

    property date now: new Date()
    readonly property var locale: Qt.locale()
    readonly property var dateFormat: format(clock.theme.settings.DateFormat || "")
    readonly property var timeFormat: format(clock.theme.settings.HourFormat || "")

    function format(pattern: string): var {
        if (pattern === "long")
            return Locale.LongFormat;
        return pattern || Locale.ShortFormat;
    }

    Timer {
        interval: 1000
        repeat: true
        running: true
        onTriggered: clock.now = new Date()
    }

    Column {
        anchors.centerIn: parent
        spacing: 6

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: clock.now.toLocaleDateString(clock.locale, clock.dateFormat)
            color: clock.theme.settings.DateTextColor
            font.family: clock.theme.baseFont.family
            font.pointSize: clock.theme.baseFont.pointSize * 2
            font.weight: Font.Medium
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: clock.now.toLocaleTimeString(clock.locale, clock.timeFormat)
            color: clock.theme.settings.TimeTextColor
            font.family: clock.theme.baseFont.family
            font.pointSize: clock.theme.baseFont.pointSize * 9
            font.weight: Font.Bold
        }
    }
}
