// choices side by side; the light one slides to what was touched
import QtQuick 2.0

Rectangle {
    id: bar
    property var names: []
    property var tags: []                         // what a test calls them, when not by their names
    property int chosen: 0
    property int high: 60
    property real part: (width - 8) / Math.max(1, names.length)
    signal picked(int which)
    height: high; radius: 18; color: "#111a21"
    Rectangle { visible: bar.chosen >= 0; x: 4 + bar.chosen * bar.part; y: 4; width: bar.part; height: bar.high - 8; radius: 14; color: "#3a6590"; Behavior on x { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } } }
    Repeater {
        model: bar.names
        Item {
            property bool on: index === bar.chosen
            x: 4 + index * bar.part; width: bar.part; height: bar.high
            Rectangle { visible: tap.pressed && !parent.on; anchors.fill: parent; anchors.margins: 4; radius: 14; color: "#26ffffff" }
            Text { anchors.centerIn: parent; text: modelData; font.pixelSize: 23; font.bold: true; color: parent.on ? app.ink : app.dim }
            MouseArea { id: tap; objectName: bar.tags.length ? bar.tags[index] : "bar:" + modelData; anchors.fill: parent; onClicked: bar.picked(index) }
        }
    }
}
