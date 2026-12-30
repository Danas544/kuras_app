// one setting with its choices side by side
import QtQuick 2.0

Item {
    id: c
    property string key: ""
    property string title: ""
    property var values: []
    property var names: []
    width: parent ? parent.width : 0; height: 112
    T { x: 4; y: 0; text: c.title }
    Bar { y: 38; width: parent.width; high: 62; names: c.names; tags: c.values.map(function (v) { return c.key + ":" + v }); chosen: app.st ? c.values.indexOf(app.st.settings[c.key]) : -1; onPicked: app.send("set?key=" + c.key + "&value=" + c.values[which]) }
}
