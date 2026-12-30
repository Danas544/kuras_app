// the discount of one chain, a cent at a time. What was touched is shown at once, and stays until the service has it too
import QtQuick 2.0

Row {
    id: o
    property string chain: ""
    property int off: 0
    property int want: -1
    property int shown: want >= 0 ? want : off
    onOffChanged: if (off === want) want = -1
    function step(by) { want = Math.max(0, Math.min(300, shown + by)); late.restart(); app.discount(chain, want) }
    Timer { id: late; interval: 4000; onTriggered: o.want = -1 }
    Btn { objectName: "off-:" + o.chain; width: 84; height: 60; label: "\u2212"; on: o.shown > 0; onClicked: o.step(-10) }
    T { width: 116; height: 60; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; font.bold: o.shown > 0; color: o.shown > 0 ? app.good : app.dim; text: o.shown > 0 ? "\u2212" + app.cents(o.shown) : "nėra" }
    Btn { objectName: "off+:" + o.chain; width: 84; height: 60; label: "+"; on: o.shown < 300; onClicked: o.step(10) }
}
