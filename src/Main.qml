import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import SddmComponents 2.0 as SDDM

Pane {
    id: root

    width: Screen.width
    height: Screen.height
    padding: 0
    focus: true
    LayoutMirroring.enabled: false
    LayoutMirroring.childrenInherit: true

    // SDDM injects these names into the greeter's context.
    // qmllint disable unqualified
    readonly property var settings: config
    readonly property var greeter: sddm
    readonly property var users: userModel
    readonly property var sessions: sessionModel
    // qmllint enable unqualified

    Theme {
        id: styling
        settings: root.settings
        baseFont: root.font
        height: root.height
    }

    font {
        family: root.settings.Font || "Sans Serif"
        pointSize: parseInt(root.settings.FontSize) || Math.floor(root.height / 80) || 13
        weight: Font.Medium
    }

    background: Background {
        theme: styling
    }

    SDDM.TextConstants {
        id: labels
    }

    MouseArea {
        anchors.fill: parent
        onClicked: forceActiveFocus()
    }

    ColumnLayout {
        width: parent.width * 0.4
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        x: {
            if (root.settings.FormPosition === "left")
                return 0;
            if (root.settings.FormPosition === "right")
                return parent.width - width;
            return (parent.width - width) / 2;
        }

        Clock {
            theme: styling
        }

        Item {
            Layout.preferredHeight: root.font.pointSize
        }

        LoginForm {
            theme: styling
            userList: root.users
            usernameLabel: labels.userName
            passwordLabel: labels.password
            loginLabel: labels.login
            session: environment.currentIndex
            onLoginRequested: (username, password, session) => root.greeter.login(username, password, session)
        }

        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredHeight: root.height / 8
            Layout.maximumHeight: Layout.preferredHeight
            spacing: root.font.pointSize * 5

            SystemButton {
                theme: styling
                icon: "../icons/shutdown.svg"
                text: labels.shutdown
                onActivated: root.greeter.powerOff()
            }

            SystemButton {
                theme: styling
                icon: "../icons/restart.svg"
                text: "Restart"
                onActivated: root.greeter.reboot()
            }

            SystemButton {
                theme: styling
                icon: "../icons/sleep.svg"
                text: "Sleep"
                onActivated: root.greeter.suspend()
            }
        }

        Item {
            Layout.preferredHeight: root.font.pointSize / 2
        }

        EnvironmentButton {
            id: environment
            theme: styling
            sessionList: root.sessions
        }
    }
}
