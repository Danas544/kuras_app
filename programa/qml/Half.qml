// the half screen, 748 x 397: only the two that matter
import QtQuick 2.0

Item {
    Where { x: 10; y: 0; most: parent.width - 100 }
    Btn { objectName: "full"; anchors.right: parent.right; anchors.rightMargin: 12; y: 0; kind: "icon"; icon: "fullscreen"; iconSize: 44; onClicked: app.fullScreenAsked() }
    Picks { id: picks; x: 16; y: 72; width: parent.width - 32; tall: 140; brief: app.noPrices() !== "" }
    T { visible: text !== ""; x: 24; y: picks.y + picks.height + 10; width: parent.width - 48; kind: "small"; color: app.warm; text: app.noPrices()
        MouseArea { objectName: "key:open"; enabled: app.keyWanted(); anchors.fill: parent; anchors.margins: -12; onClicked: app.askKey(app.st.key_here, "") } }
}
