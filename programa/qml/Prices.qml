// the stations: where to go first, and all the others below; everything scrolls together
import QtQuick 2.0

ListView {
    id: list
    property bool byPrice: app.priced && app.st !== null && app.st.settings.sort === "price"
    property string note: app.noPrices()
    boundsBehavior: Flickable.StopAtBounds; clip: true
    model: app.items.length                       // only the number: what is in a line may change without the list jumping back to its top
    header: Item {
        width: list.width; height: sorting.y + 62
        T { id: said; visible: list.note !== "" && !app.keyWanted(); x: 6; width: parent.width - 12; kind: "small"; color: app.warm; text: list.note }
        Rectangle {
            id: ask
            visible: app.keyWanted(); width: parent.width; height: 60; radius: 20; color: touch.pressed ? app.pressed : "#463c27"
            T { x: 20; width: parent.width - 70; anchors.verticalCenter: parent.verticalCenter; color: app.warm; text: list.note }
            Ic { name: "chevron_right"; size: 34; anchors.right: parent.right; anchors.rightMargin: 14; anchors.verticalCenter: parent.verticalCenter }
            MouseArea { id: touch; objectName: "key:open"; anchors.fill: parent; onClicked: app.askKey(app.st.key_here, "") }
        }
        Picks { id: picks; y: ask.visible ? 68 : said.visible ? 32 : 0; width: parent.width; tall: 164 }
        Item {
            id: sorting
            y: picks.y + picks.height + 14; width: parent.width; height: 50
            T { x: 6; anchors.verticalCenter: parent.verticalCenter; kind: "small"; font.bold: true; text: "Iki " + app.reach() + " tiesia linija" }
            Bar { visible: app.priced; anchors.right: parent.right; width: 300; high: 50; names: ["Kaina", "Atstumas"]; chosen: list.byPrice ? 0 : 1; onPicked: app.send("set?key=sort&value=" + (which === 0 ? "price" : "near")) }
        }
    }
    delegate: Line { width: list.width; number: index; s: index < app.items.length ? app.items[index] : null; group: index === 0 && app.favs > 0 ? "Mėgstamos" : app.favs > 0 && index === app.favs ? "Kitos" : "" }
    footer: T { width: list.width; height: 56; verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter; kind: "small"; font.pixelSize: 17; text: app.got ? "Duomenys: " + app.got.credit : "" }
}
