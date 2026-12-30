// full screen: where and which fuel at the top, the ways to look at the bottom, the stations between them
import QtQuick 2.0

Item {
    Where { x: 10; y: 6; most: parent.width - 180 }
    Row {
        anchors.right: parent.right; anchors.rightMargin: 12; y: 6
        Btn { objectName: "refresh"; kind: "icon"; icon: "refresh"; busy: app.refreshing || (app.st !== null && app.st.busy); onClicked: app.refresh() }
        Btn { objectName: "settings"; kind: "icon"; icon: "settings"; onClicked: app.page = "settings" }
    }
    Fuels { x: 20; y: 84; width: parent.width - 40; high: 56 }
    Loader { x: 20; y: 154; width: parent.width - 40; height: parent.height - y - tabs.height; source: app.tab + ".qml" }
    Tabs { id: tabs; anchors.bottom: parent.bottom; width: parent.width; height: 82 }
}
