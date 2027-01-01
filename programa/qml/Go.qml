// a station from close by: its price with the discount, the way to it by the car's navigation, and a code for the phone's camera
import QtQuick 2.0

Rectangle {
    id: g
    property var s: app.fresh(app.chosen)
    color: "#99060b0f"
    MouseArea { anchors.fill: parent; onClicked: app.chosen = null }
    Rectangle {
        id: sheet
        width: parent.width; height: Math.min(parent.height, 397); y: parent.height - height; radius: 28; color: "#22313e"
        NumberAnimation on y { from: g.height; to: g.height - sheet.height; duration: 220; easing.type: Easing.OutCubic }
        Rectangle { visible: !app.tile; anchors.bottom: parent.bottom; width: parent.width; height: 28; color: parent.color }
        MouseArea { anchors.fill: parent }
        Item {
            x: 20; width: 404; height: parent.height
            Logo { id: logo; y: 18; size: 62; name: g.s ? g.s.name : "" }
            T { x: 78; y: 18; width: parent.width - 78; kind: "head"; font.pixelSize: 28; text: g.s ? g.s.name : "" }
            T { x: 78; y: 54; width: parent.width - 78; kind: "small"; text: g.s ? g.s.addr : "" }
            Price { id: digits; visible: g.s !== null && g.s.price > 0; y: 88; size: 52; value: g.s ? g.s.price : 0; ink: g.s ? app.heat(g.s.price) : app.ink }
            T { x: digits.visible ? digits.width + 14 : 0; y: digits.visible ? 122 : 100; width: parent.width - x; kind: digits.visible ? "small" : "head"; text: g.s ? app.distance(g.s.m) + " " + app.way(g.s) : "" }
            T { x: digits.width + 14; y: 94; width: parent.width - x; kind: "small"; visible: digits.visible; text: !g.s ? "" : app.priceUnit() + (g.s.off ? ", be nuolaidos " + app.price(g.s.price + g.s.off) : app.about(g.s) !== "" ? ", " + app.about(g.s) : "") }
            T { visible: off.visible; y: 162; width: 110; height: 60; verticalAlignment: Text.AlignVCenter; kind: "small"; elide: Text.ElideNone; wrapMode: Text.Wrap; text: "Mano nuolaida" }
            Off { id: off; visible: app.lt && digits.visible; anchors.right: parent.right; y: 162; chain: g.s ? g.s.name : ""; off: g.s ? g.s.off : 0 }
            T { visible: !off.visible; y: 162; width: parent.width; height: 60; kind: "small"; wrapMode: Text.Wrap; text: g.s ? app.about(g.s) : "" }
            Btn { objectName: "go:yes"; y: 236; width: parent.width; kind: "fill"; label: "Automobilio navigacija"; onClicked: app.navigate(g.s) }
            Row {
                y: 316; spacing: 12
                Btn { objectName: "star"; visible: g.s !== null && g.s.id > 0; kind: "icon"; color: g.s && g.s.fav ? "#4a4a2e" : "#364d60"; height: 62; icon: g.s && g.s.fav ? "star_on" : "star_outline"; iconSize: 30; onClicked: app.favourite(g.s) }
                Btn { id: fill; objectName: "go:fill"; visible: !app.charging && app.got !== null && app.got.currency === "EUR"; width: 180; height: 62; label: "Įpyliau čia"; onClicked: app.filling = g.s }
                Btn { objectName: "go:no"; width: 404 - (g.s && g.s.id > 0 ? 84 : 0) - (fill.visible ? 192 : 0); height: 62; label: "Uždaryti"; onClicked: app.chosen = null }
            }
        }
        Column {
            anchors.right: parent.right; anchors.rightMargin: 18; y: 14; width: 288; spacing: 8
            Bar { width: parent.width; high: 44; names: ["Waze", "Google"]; chosen: app.byWaze ? 0 : 1; onPicked: app.byWaze = which === 0 }
            Qr { objectName: "qr"; width: parent.width; text: g.s ? app.phoneLink(g.s) : "" }
            T { width: parent.width; horizontalAlignment: Text.AlignHCenter; kind: "small"; font.pixelSize: 18; text: "Stovint nuskenuok telefonu" }
        }
    }
}
