import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Column {
    id: login

    required property Theme theme

    required property int session
    required property var userList
    required property string usernameLabel
    required property string passwordLabel
    required property string loginLabel

    signal loginRequested(string username, string password, int session)

    Layout.alignment: Qt.AlignHCenter
    Layout.preferredWidth: parent.width / 2
    spacing: 6

    function submit(): void {
        if (username.input.text.length > 0)
            login.loginRequested(username.input.text, password.input.text, login.session);
    }

    ComboBox {
        id: users
        visible: false
        model: login.userList
        currentIndex: model.lastIndex
        textRole: "name"
    }

    AuthField {
        id: username
        theme: login.theme
        placeholder: login.usernameLabel
        input.text: users.currentText
        input.KeyNavigation.down: password.input
        input.onAccepted: {
            if (password.input.text.length === 0)
                password.input.forceActiveFocus();
            else
                login.submit();
        }
    }

    AuthField {
        id: password
        theme: login.theme
        placeholder: login.passwordLabel
        input.echoMode: TextInput.Password
        input.passwordCharacter: "•"
        input.focus: true
        input.KeyNavigation.down: submitButton
        input.onAccepted: login.submit()
    }

    Item {
        width: parent.width
        height: login.theme.baseFont.pointSize * 9

        ButtonArea {
            id: submitButton
            theme: login.theme
            anchors.centerIn: parent
            width: parent.width
            height: login.theme.baseFont.pointSize * 3
            normalColor: login.theme.settings.LoginButtonBackgroundColor
            hoverColor: login.theme.settings.HoverLoginButtonBackgroundColor
            pressedColor: Qt.darker(hoverColor, 1.18)
            onActivated: login.submit()

            Rectangle {
                anchors.fill: parent
                radius: 24
                color: submitButton.tint

                Text {
                    anchors.centerIn: parent
                    text: login.loginLabel
                    color: login.theme.settings.LoginButtonTextColor
                    font.pointSize: login.theme.baseFont.pointSize
                    font.family: login.theme.baseFont.family
                    font.weight: Font.Bold
                }
            }
        }
    }
}
