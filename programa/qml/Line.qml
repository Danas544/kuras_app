// one station of a list: its sign, where it is, what it asks, and the star that keeps it at the top
import QtQuick 2.0

Item {
    id: l
    property var s: null
    property int number: 0
    property string group: ""                     // the words above it when a new group begins with it
    height: s === null ? 0 : (group !== "" ? 44 : 0) + 86
    T { visible: l.group !== ""; x: 6; y: 12; kind: "small"; font.bold: true; text: l.group }
    Rectangle {
        anchors.bottom: parent.bottom; anchors.bottomMargin: 6; width: parent.width; height: 80; radius: 20; color: tap.pressed ? app.pressed : app.card
        MouseArea { id: tap; objectName: "row:" + l.number; anchors.fill: parent; onClicked: app.chosen = l.s }
        Logo { x: 14; anchors.verticalCenter: parent.verticalCenter; size: 54; name: l.s ? l.s.name : "" }
        T { id: title; x: 84; y: 10; kind: "head"; width: Math.min(implicitWidth, parent.width - 84 - 210 - (mark.visible ? mark.implicitWidth + 12 : 0)); text: l.s ? l.s.name : "" }
        T { id: mark; visible: text !== ""; x: title.x + title.width + 12; anchors.baseline: title.baseline; font.pixelSize: 19; font.bold: true
            color: l.s && l.s.cheapest ? app.good : l.s && l.s.best ? app.warm : app.blue; text: !l.s ? "" : l.s.cheapest ? "pigiausia" : l.s.best ? "apsimoka labiausiai" : l.s.nearest ? "artimiausia" : "" }
        T { x: 84; y: 43; kind: "small"; width: parent.width - 84 - 210; text: !l.s ? "" : (l.s.price ? app.distance(l.s.m) + ", " : "") + (app.about(l.s) !== "" ? app.about(l.s) + (l.s.addr !== "" ? ", " : "") : "") + l.s.addr }
        Price { id: digits; visible: l.s !== null && l.s.price > 0; anchors.right: star.left; y: l.s && l.s.off ? 6 : 17; value: l.s ? l.s.price : 0; size: 36; ink: l.s ? app.heat(l.s.price) : app.ink }
        T { visible: digits.visible && l.s.off > 0; anchors.right: star.left; y: 48; kind: "small"; font.pixelSize: 18; text: l.s ? "nuolaida " + app.cents(l.s.off) : "" }
        T { visible: !digits.visible; anchors.right: star.left; anchors.verticalCenter: parent.verticalCenter; text: l.s ? app.distance(l.s.m) : "" }
        Star { id: star; objectName: "star:" + l.number; anchors.right: parent.right; height: parent.height; s: l.s }
    }
}
