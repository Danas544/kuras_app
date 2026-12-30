// the sign of a chain; for one that has none here, its first letter on a colour of its own
import QtQuick 2.0

Item {
    id: l
    property string name: ""
    property int size: 56
    property string file: known(name.toLowerCase())
    width: size; height: size
    function known(n) {
        var all = [["circle k", "circlek"], ["neste", "neste"], ["orlen", "orlen"], ["viada", "viada"], ["baltic petroleum", "baltic"], ["emsi", "emsi"], ["jozita", "jozita"], ["alauša", "alausa"], ["stateta", "stateta"], ["saurida", "saurida"], ["trevena", "trevena"], ["ignitis", "ignitis"]]
        for (var i = 0; i < all.length; i++) if (n.indexOf(all[i][0]) === 0) return all[i][1]
        return ""
    }
    function tint(n) { for (var i = 0, h = 7; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) % 9973; return ["#3f6f8f", "#6a5f94", "#3c7d6e", "#8a6a3a", "#8b5366", "#55707f"][h % 6] }
    Image { visible: l.file !== ""; anchors.fill: parent; smooth: true; source: l.file === "" ? "" : "logos/" + l.file + ".png" }
    Rectangle {
        visible: l.file === ""; anchors.fill: parent; radius: width / 2; color: l.tint(l.name)
        Text { anchors.centerIn: parent; text: l.name === "" ? "?" : l.name.charAt(0).toUpperCase(); color: "#ffffff"; font.pixelSize: l.size * 0.5; font.bold: true }
    }
}
