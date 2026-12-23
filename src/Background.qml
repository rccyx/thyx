import QtQuick
import QtMultimedia
import Qt5Compat.GraphicalEffects

Rectangle {
    id: backdrop

    required property Theme theme

    color: "black"
    readonly property string path: backdrop.theme.settings.Background || ""
    readonly property url media: path ? Qt.resolvedUrl("../" + path) : ""
    readonly property bool video: /\.(avi|mp4|mov|mkv|m4v|webm)$/i.test(path)
    readonly property real blur: {
        const amount = backdrop.theme.settings.Blur === "" ? 0.4 : Number(backdrop.theme.settings.Blur);
        return isNaN(amount) ? 0.4 : Math.max(0, Math.min(1, amount));
    }
    readonly property real blurRadius: backdrop.blur * 64
    readonly property int bleed: Math.ceil(blurRadius * 2)

    Image {
        id: wallpaper
        anchors.fill: parent
        source: backdrop.video ? "" : backdrop.media
        clip: true
        fillMode: Image.PreserveAspectCrop
        visible: status === Image.Ready
    }

    VideoOutput {
        id: output
        anchors.fill: parent
        visible: backdrop.video
        fillMode: VideoOutput.PreserveAspectCrop
    }

    MediaPlayer {
        videoOutput: output
        autoPlay: backdrop.video
        loops: MediaPlayer.Infinite
        source: backdrop.video ? backdrop.media : ""
    }

    Item {
        anchors.fill: parent
        clip: true
        visible: backdrop.blur > 0 && !backdrop.video

        FastBlur {
            anchors.fill: parent
            anchors.margins: -backdrop.bleed
            source: wallpaper
            radius: backdrop.blurRadius
            transparentBorder: false
        }
    }
}
