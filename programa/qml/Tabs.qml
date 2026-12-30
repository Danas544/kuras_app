// the four ways to look, within reach of the thumb
import QtQuick 2.0

Rectangle {
    id: t
    property var all: [["Prices", "list", "Kainos"], ["Around", "around", "Aplink"]].concat(app.stars && !app.charging ? [["Favourites", "star", "Mėgstamos"]] : []).concat(app.lt && !app.charging ? [["Discounts", "percent", "Nuolaidos"]] : [])
    color: "#111a21"
    Repeater {
        model: t.all.length
        Item {
            property var k: t.all[index]
            property bool on: app.tab === k[0]
            x: index * width; width: t.width / t.all.length; height: t.height
            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; y: 8; width: 84; height: 40; radius: 20; color: parent.on ? "#2f5f8c" : touch.pressed ? app.pressed : "transparent"; Behavior on color { ColorAnimation { duration: 160 } } }
            Ic { anchors.horizontalCenter: parent.horizontalCenter; y: 12; size: 32; name: parent.k[1]; opacity: parent.on ? 1 : 0.65 }
            T { anchors.horizontalCenter: parent.horizontalCenter; y: 50; kind: "small"; color: parent.on ? app.ink : app.dim; font.bold: parent.on; text: parent.k[2] }
            MouseArea { id: touch; objectName: "tab:" + parent.k[0]; anchors.fill: parent; onClicked: app.tab = parent.k[0] }
        }
    }
}
