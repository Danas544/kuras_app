// a station that matters: "wide" is the one to go to, large as a sign at the road; the other is a line below it
import QtQuick 2.0

Rectangle {
    id: c
    property var s: null
    property string label: ""
    property string kind: "near"                  // cheap, near, both, none
    property string empty: ""
    property bool wide: true
    property color tone: kind === "cheap" || kind === "both" ? app.good : kind === "near" ? app.blue : app.dim
    property bool low: wide && height < 150        // the half screen: one line less
    property real side: s && s.price ? Math.max(digits.width, under.implicitWidth) : Math.max(far.width, there.implicitWidth)
    radius: 24; color: tap.pressed ? app.pressed : app.card
    MouseArea { id: tap; anchors.fill: parent; enabled: c.s !== null; onClicked: app.chosen = c.s }
    T { visible: c.s === null; x: 24; width: parent.width - 48; anchors.verticalCenter: parent.verticalCenter; wrapMode: Text.Wrap; font.pixelSize: 23; color: app.dim; text: c.empty }
    Item {
        visible: c.s !== null; anchors.fill: parent
        Logo { id: logo; x: c.wide ? 22 : 16; anchors.verticalCenter: parent.verticalCenter; size: c.wide ? 96 : 56; name: c.s ? c.s.name : "" }
        Column {
            x: logo.x + logo.width + (c.wide ? 22 : 16); anchors.verticalCenter: parent.verticalCenter; width: parent.width - x - c.side - 40; spacing: c.wide ? 3 : 0
            T { width: parent.width; font.pixelSize: 20; font.bold: true; color: c.tone; text: c.label }
            T { width: parent.width; kind: "head"; font.pixelSize: c.wide ? 31 : 25; text: c.s ? c.s.name : "" }
            T { visible: c.wide; width: parent.width; kind: "small"; color: c.s && (c.s.open === 2 || (!app.priced && !app.charging && !c.s.premium)) ? app.warm : app.dim
                text: !c.s ? "" : [c.s.price ? app.distance(c.s.m) + " " + app.way(c.s) : "", app.about(c.s), c.low ? c.s.addr : ""].filter(function (x) { return x !== "" }).join(", ") }
            T { visible: c.wide && !c.low; width: parent.width; kind: "small"; text: c.s ? c.s.addr : "" }
        }
        Item {
            anchors.right: parent.right; anchors.rightMargin: c.wide ? 24 : 20; width: c.side; height: parent.height
            Price { id: digits; objectName: "big"; visible: c.s !== null && c.s.price > 0; value: c.s ? c.s.price : 0; size: c.wide ? 72 : 42; ink: c.wide ? c.tone : app.ink; anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: c.wide ? -12 : -8 }
            T { id: far; visible: !digits.visible; anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: c.wide ? 50 : 34; font.bold: true; text: c.s ? app.distance(c.s.m) : "" }
            T { id: under; visible: digits.visible; anchors.right: parent.right; y: digits.y + digits.height - (c.wide ? 14 : 8); kind: "small"
                text: !c.s ? "" : !c.wide ? app.distance(c.s.m) + " " + app.way(c.s) : app.priceUnit() + (c.s.off ? ", nuolaida " + app.cents(c.s.off) : "") }
            T { id: there; visible: far.visible; anchors.right: parent.right; y: far.y + far.height - 6; kind: "small"; text: c.s ? app.way(c.s) : "" }
        }
    }
}
