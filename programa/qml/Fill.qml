// "Įpyliau čia": the litres, what it cost and the odometer, typed on one sheet; the record goes to the book, "Knygelė"
import QtQuick 2.0

Rectangle {
    id: g
    property var s: app.filling
    property int at: 0                            // what the keys write into: litres, cost, odometer
    property var typed: ["", "", ""]
    property bool own: false                      // the cost was typed, not reckoned
    property bool full: true
    property int ml: hundredths(typed[0]) * 10
    property int cents: own ? hundredths(typed[1]) : s ? Math.round(ml * s.price / 10000) : 0
    property int saved: own || !s ? 0 : Math.round(ml * s.off / 10000)
    property bool ok: ml >= 100 && ml <= 300000 && cents > 0 && !sending
    property bool sending: false
    property int doubted: -1                      // the odometer that was asked about: pressed again, it is right
    function hundredths(t) { var p = t.split(","); return Number(p[0] || 0) * 100 + Number(((p[1] || "") + "00").substr(0, 2)) }
    function euros(c) { return Math.floor(c / 100) + "," + ("0" + c % 100).slice(-2) }
    function put(t) { var v = typed.slice(); v[at] = t; if (at === 1) own = t !== ""; typed = v }
    function key(k) {
        var t = typed[at], c = t.indexOf(",")
        if (k === "<") { put(t.substr(0, t.length - 1)); return }
        if (k === ",") { if (at < 2 && c < 0) put((t === "" ? "0" : t) + ","); return }
        if (c >= 0 ? t.length - c > 2 : t.length >= (at === 2 ? 6 : 3)) return
        put(t === "0" ? k : t + k)
    }
    function shown(i) { return i === 0 ? (typed[0] === "" ? "0" : typed[0]) + " l" : i === 1 ? (own ? typed[1] : euros(cents)) + " €" : typed[2] === "" ? "nebūtina" : typed[2].replace(/(\d)(?=(\d{3})+$)/g, "$1 ") + " km" }
    function save() {
        sending = true
        var d = new Date()
        app.send("fill?day=" + Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000) + "&ml=" + ml + "&ct=" + cents + "&saved=" + saved + "&km=" + Number(typed[2] || 0) + "&full=" + (full ? 1 : 0) + "&sure=" + (doubted === Number(typed[2] || 0) ? 1 : 0) + "&name=" + encodeURIComponent(s.name.substr(0, 24)), function (r) {
            sending = false
            if (r && r.ok) { app.filling = null; app.chosen = null; app.say(app.st && app.st.book ? "Įrašyta. Rasi „Knygelės“ išlaidose." : "Įrašyta. Įdiek „Knygelę“, ir ji šį įrašą pasiims.") }
            else if (r) { if (r.error.indexOf("does not fit") >= 0) { doubted = Number(typed[2] || 0); at = 2 } }
            else app.say("Įrašyti nepavyko. Bandyk dar kartą.")
        })
    }
    color: "#99060b0f"
    MouseArea { anchors.fill: parent }
    Rectangle {
        id: sheet
        width: parent.width; height: Math.min(parent.height, 397); y: parent.height - height; radius: 28; color: "#22313e"
        Rectangle { visible: !app.tile; anchors.bottom: parent.bottom; width: parent.width; height: 28; color: parent.color }
        Item {
            x: 20; width: 366; height: parent.height
            T { y: 14; width: parent.width; kind: "head"; font.pixelSize: 28; text: "Įpyliau čia" }
            T { y: 50; width: parent.width; kind: "small"; text: g.s ? g.s.name + (g.saved ? ", nuolaida " + g.euros(g.saved) + " €" : "") : "" }
            Repeater {
                model: ["Litrai", "Suma", "Rida"]
                Rectangle {
                    y: 84 + index * 60; width: 366; height: 54; radius: 14; color: g.at === index ? "#3a5870" : app.card
                    T { x: 18; anchors.verticalCenter: parent.verticalCenter; text: modelData }
                    T { objectName: "fill:value" + index; anchors.right: parent.right; anchors.rightMargin: 18; anchors.verticalCenter: parent.verticalCenter; kind: index === 2 && g.typed[2] === "" ? "small" : "head"; text: g.shown(index) }
                    MouseArea { objectName: "fill:row" + index; anchors.fill: parent; onClicked: g.at = index }
                }
            }
            Rectangle {
                y: 264; width: 366; height: 54; radius: 14; color: app.card
                T { x: 18; anchors.verticalCenter: parent.verticalCenter; text: "Pilnas bakas" }
                T { anchors.right: parent.right; anchors.rightMargin: 18; anchors.verticalCenter: parent.verticalCenter; kind: "head"; color: g.full ? app.good : app.dim; text: g.full ? "Taip" : "Ne" }
                MouseArea { objectName: "fill:full"; anchors.fill: parent; onClicked: g.full = !g.full }
            }
            Btn { objectName: "fill:yes"; y: 325; width: 232; height: 60; kind: "fill"; label: "Įrašyti"; on: g.ok; onClicked: g.save() }
            Btn { objectName: "fill:no"; x: 240; y: 325; width: 126; height: 60; label: "Atgal"; on: !g.sending; onClicked: app.filling = null }
        }
        Grid {
            x: 404; y: 14; columns: 3; spacing: 8
            Repeater {
                model: ["1", "2", "3", "4", "5", "6", "7", "8", "9", ",", "0", "<"]
                Rectangle {
                    width: 103; height: 86; radius: 16; color: k.pressed ? "#4c6a82" : "#2d4152"; opacity: modelData === "," && g.at === 2 ? 0.3 : 1
                    Ic { visible: modelData === "<"; anchors.centerIn: parent; size: 36; name: "backspace" }
                    Text { visible: modelData !== "<"; anchors.centerIn: parent; text: modelData; color: app.ink; font.pixelSize: 36; font.bold: true }
                    MouseArea { id: k; objectName: "fill:key" + modelData; anchors.fill: parent; onClicked: g.key(modelData) }
                }
            }
        }
    }
}
