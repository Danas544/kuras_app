// a price as on the pylon of a station: the last digit, the tenth of a cent, small and raised
import QtQuick 2.0

Item {
    id: p
    property int value: 0
    property int size: 40
    property color ink: app.ink
    property bool split: app.got !== null && app.got.currency === "EUR"
    property string all: value > 0 ? app.price(value) : ""
    width: whole.width + (last.visible ? last.width + size * 0.03 : 0); height: whole.height; baselineOffset: whole.baselineOffset
    Text { id: whole; text: p.split ? p.all.slice(0, -1) : p.all; color: p.ink; font.pixelSize: p.size; font.bold: true }
    Text { id: last; visible: p.split && p.all !== ""; x: whole.width + p.size * 0.03; y: whole.baselineOffset - baselineOffset - 0.71 * (p.size - font.pixelSize); text: p.all.slice(-1); color: p.ink; font.pixelSize: Math.round(p.size * 0.56); font.bold: true }
}
