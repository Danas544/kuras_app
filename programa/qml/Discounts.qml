// what a chain takes off for the user: counted into every price of it
import QtQuick 2.0

ListView {
    id: list
    clip: true; boundsBehavior: Flickable.StopAtBounds; spacing: 8
    model: app.chains.length
    Component.onCompleted: app.readChains()
    header: T { width: list.width; height: 74; x: 6; kind: "small"; wrapMode: Text.Wrap; text: app.chains.length === 0 ? "Tinklų sąrašas atsiras, kai bus gautos kainos." : "Įrašyk, kiek centų nuo litro gauni su savo kortele ar programėle. Kainos visur bus rodomos jau su nuolaida." }
    delegate: Rectangle {
        property var c: index < app.chains.length ? app.chains[index] : null
        width: list.width; height: 84; radius: 20; color: app.card
        Logo { x: 14; anchors.verticalCenter: parent.verticalCenter; size: 54; name: parent.c ? parent.c.name : "" }
        T { x: 84; y: 13; width: parent.width - 84 - 316; kind: "head"; text: parent.c ? parent.c.name : "" }
        T { x: 84; y: 45; kind: "small"; text: parent.c ? "Degalinių: " + parent.c.count : "" }
        Off { anchors.right: parent.right; anchors.rightMargin: 12; anchors.verticalCenter: parent.verticalCenter; chain: parent.c ? parent.c.name : ""; off: parent.c ? parent.c.off : 0 }
    }
}
