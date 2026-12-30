import QtQuick 2.0

Item {
    id: k
    property var s: null
    property bool on: s !== null && s.fav
    visible: s !== null && s.id > 0               // not every source has numbers that last
    width: visible ? 74 : 20
    Ic { id: ic; anchors.centerIn: parent; size: 34; name: k.on ? "star_on" : "star_outline"; opacity: k.on ? 1 : 0.45; scale: touch.pressed ? 1.35 : 1; Behavior on scale { NumberAnimation { duration: 140 } } }
    MouseArea { id: touch; anchors.fill: parent; onClicked: app.favourite(k.s) }
}
