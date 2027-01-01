// the stations as they lie around the car, north at the top. What stands too close to a better one is only a dot
import QtQuick 2.0

Item {
    id: a
    property int span: app.st ? parseInt(app.st.settings.radius, 10) : 10      // kilometres from the middle to the outer ring
    property real reach: Math.min(width, height - 64) / 2 - 24
    property bool wide: app.st !== null && span > parseInt(app.st.settings.radius, 10)      // farther than the list goes: asked for by itself
    property var items: wide && app.farKm === span ? app.far : app.items
    property var spots: lay(items, span, reach)
    function ask() { if (app.st && span > parseInt(app.st.settings.radius, 10)) app.readFar(span) }
    onSpanChanged: { app.farKm = 0; ask() }
    Connections { target: app; onStampChanged: a.ask() }
    function round(m) { return app.distance(m).replace(/[,.]0 /, " ") }
    function lay(items, km, r) {
        // taken from the start: the car, the letter of the north, and what the rings are called
        var out = [], order = [], least = -1, i, k, n, taken = [[-30, -30, 60, 60], [-18, -r, 36, 36], [-46, r - 34, 92, 32], [-46, r / 2 - 34, 92, 32]]
        for (i = 0; i < items.length; i++) { order.push(i); out.push({ x: items[i].east / km / 1000 * r, y: -items[i].north / km / 1000 * r, seen: items[i].m <= km * 1020, tag: false, dx: 0, dy: 0 }); if (out[i].seen && items[i].price && (least < 0 || items[i].price < items[least].price)) least = i }
        function weight(s) { return s.cheapest ? 0 : s.nearest ? 1 : s.fav ? 2 : s.best ? 3 : s.price ? 4 + s.price / 1000 : 9 + s.m / 1000 }
        function free(b) { for (k = 0; k < taken.length; k++) if (b[0] < taken[k][0] + taken[k][2] && taken[k][0] < b[0] + b[2] && b[1] < taken[k][1] + taken[k][3] && taken[k][1] < b[1] + b[3]) return false; return true }
        order.sort(function (p, q) { return weight(items[p]) - weight(items[q]) })
        for (i = 0; i < order.length; i++) {
            var o = out[order[i]], must = items[order[i]].cheapest || items[order[i]].nearest || order[i] === least, tries = [[0, 0]]
            for (n = 6; must && n <= 132; n += 6) { var out1 = o.y < 0 ? -n : n; tries.push([0, out1], [0, -out1]) }      // these, and the cheapest of those in sight, always show their price: as near to their dot as there is room
            for (n = 0; o.seen && !o.tag && n < tries.length; n++) {
                if (Math.abs(o.y + tries[n][1]) > r) continue
                var box = [o.x + tries[n][0] - 66, o.y + tries[n][1] - 24, 132, 48]
                if (free(box)) { o.tag = true; o.dx = tries[n][0]; o.dy = tries[n][1]; taken.push(box) }
            }
        }
        return out
    }
    Item {
        id: field
        width: parent.width; height: parent.height - 64; clip: true
        Repeater {
            model: [1, 0.5]
            Rectangle {
                anchors.centerIn: parent; width: a.reach * 2 * modelData; height: width; radius: width / 2; color: modelData === 1 ? "#1d2a35" : "#233240"; border.width: 2; border.color: "#33475a"
                T { anchors.horizontalCenter: parent.horizontalCenter; anchors.bottom: parent.bottom; anchors.bottomMargin: 6; kind: "small"; font.pixelSize: 18; text: a.round(a.span * 1000 * modelData) }
            }
        }
        T { anchors.horizontalCenter: parent.horizontalCenter; y: field.height / 2 - a.reach + 6; kind: "small"; font.bold: true; text: "Š" }
        Rectangle { z: 1.5; anchors.centerIn: parent; width: 54; height: 54; radius: 27; color: app.blue; Ic { anchors.centerIn: parent; name: "navigation"; size: 32 } }
        Repeater {
            model: a.items.length
            Item {
                id: spot
                property var s: index < a.items.length ? a.items[index] : null
                property var at: index < a.spots.length ? a.spots[index] : null
                visible: s !== null && at !== null && at.seen; z: at && at.tag ? (s && (s.cheapest || s.nearest) ? 3 : 2) : 1
                x: field.width / 2 + (at ? at.x : 0); y: field.height / 2 + (at ? at.y : 0)
                Behavior on x { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
                Behavior on y { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
                Rectangle { visible: spot.at !== null && (!spot.at.tag || (Math.abs(spot.at.dy) > 30 && spot.at.x * spot.at.x + spot.at.y * spot.at.y > 900)); anchors.centerIn: parent; width: 14; height: 14; radius: 7; color: !(spot.at && spot.at.tag) ? app.dim : spot.s && spot.s.cheapest ? app.good : app.blue }
                MouseArea { enabled: spot.at !== null && !spot.at.tag; anchors.centerIn: parent; width: 40; height: 40; onClicked: app.chosen = spot.s }
                Loader {                                  // most are only a dot: no price is made for those
                    property var one: spot.s
                    property int number: index
                    active: spot.at !== null && spot.at.tag; sourceComponent: tag
                    anchors.centerIn: parent; anchors.verticalCenterOffset: spot.at ? spot.at.dy : 0
                }
            }
        }
    }
    Component {
        id: tag
        Rectangle {
            width: 126; height: 44; radius: 22; color: touch.pressed ? app.pressed : "#0f171e"
            border.width: one && (one.cheapest || one.nearest) ? 3 : 1; border.color: one && one.cheapest ? app.good : one && one.nearest ? app.blue : "#4a6072"
            Logo { x: 5; anchors.verticalCenter: parent.verticalCenter; size: 34; name: one ? one.name : "" }
            Price { visible: one !== null && one.price > 0; x: 45; anchors.verticalCenter: parent.verticalCenter; size: 26; value: one ? one.price : 0; ink: one ? app.heat(one.price) : app.ink }
            T { visible: one !== null && !one.price; x: 45; width: 74; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 21; text: one ? app.distance(one.m) : "" }
            MouseArea { id: touch; objectName: "spot:" + number; anchors.fill: parent; onClicked: app.chosen = one }
        }
    }
    Bar { objectName: "span"; anchors.bottom: parent.bottom; width: parent.width; high: 52; property var all: [2, 5, 10, 25]; names: [a.round(2000), a.round(5000), a.round(10000), a.round(25000)]; chosen: all.indexOf(a.span); onPicked: a.span = all[which] }
}
