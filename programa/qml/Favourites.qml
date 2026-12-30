import QtQuick 2.0

Item {
    ListView {
        id: list
        anchors.fill: parent; clip: true; boundsBehavior: Flickable.StopAtBounds; model: app.favs
        delegate: Line { width: list.width; number: index; s: index < app.items.length ? app.items[index] : null }
    }
    Column {
        visible: app.favs === 0; anchors.centerIn: parent; width: parent.width - 120; spacing: 18
        Ic { anchors.horizontalCenter: parent.horizontalCenter; name: "star_outline"; size: 72 }
        T { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; font.pixelSize: 26; text: "Paliesk žvaigždutę prie degalinės, ir ji visada bus sąrašo viršuje." }
        Btn { anchors.horizontalCenter: parent.horizontalCenter; label: "Rodyti degalines"; onClicked: app.tab = "Prices" }
    }
}
