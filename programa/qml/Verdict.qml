// is it worth going to the cheapest: green for yes, amber for no. A tap goes to the station that is worth it
import QtQuick 2.0

Rectangle {
    id: r
    property var v: app.verdict()
    property color tone: v && v.yes ? app.good : app.warm
    visible: v !== null; radius: 20; color: touch.pressed ? app.pressed : v && v.yes ? "#1f4539" : "#463c27"
    MouseArea { id: touch; anchors.fill: parent; enabled: r.v !== null && r.v.to !== null; onClicked: app.chosen = r.v.to }
    T { x: 22; y: 8; width: parent.width - 76; kind: "head"; font.pixelSize: 24; color: r.tone; text: r.v ? r.v.head : "" }
    T { x: 22; y: 39; width: parent.width - 76; kind: "small"; color: "#d5dfe4"; text: r.v ? r.v.text : "" }
    Ic { visible: r.v !== null && r.v.to !== null; name: "chevron_right"; size: 34; anchors.right: parent.right; anchors.rightMargin: 14; anchors.verticalCenter: parent.verticalCenter }
}
