import QtQuick 2.0

Item {
    id: pg
    Head { id: head; title: "Nustatymai"; onBack: app.page = "" }
    Flickable {
        y: head.height; width: parent.width; height: parent.height - y; clip: true; boundsBehavior: Flickable.StopAtBounds
        contentWidth: width; contentHeight: col.height + 30; flickableDirection: Flickable.VerticalFlick
        Column {
            id: col
            x: 24; width: parent.width - 48; spacing: 12
            Choice { key: "radius"; title: "Pigiausios ieškoti iki"; values: ["5", "10", "25"]; names: app.miles ? ["3 mylios", "6 mylios", "16 mylių"] : ["5 km", "10 km", "25 km"] }
            Choice { key: "unit"; title: "Atstumas"; values: ["auto", "km", "mi"]; names: ["Kaip automobilyje", "km", "mylios"] }
            Stepper { key: "use"; title: "Automobilio sąnaudos"; unit: "l/100 km"; own: app.st && app.st.car_use ? app.st.car_use / 10 : 8; note: !app.st || !auto_ ? "Nustatei pats" : app.st.car_use ? "Iš kelionės kompiuterio" : "Automobilis dar nepasakė"; values: ["4", "4.5", "5", "5.5", "6", "6.5", "7", "7.5", "8", "8.5", "9", "9.5", "10", "10.5", "11", "11.5", "12", "12.5", "13", "13.5", "14", "14.5", "15", "15.5", "16", "16.5", "17", "17.5", "18", "18.5", "19", "19.5", "20"] }
            Btn { visible: app.st !== null && app.st.settings.use !== "auto"; objectName: "use:auto"; label: app.st && app.st.car_use ? "Imti iš automobilio: " + (app.st.car_use / 10) + " l/100 km" : "Imti iš automobilio"; onClicked: app.send("set?key=use&value=auto") }
            Stepper { key: "fill"; title: "Kiek pili"; unit: "l"; note: app.st && app.st.settings.fill === "50" ? "Pilnas XC60 T8 bakas" : "Pilnas bakas – 50 l"; values: ["10", "15", "20", "25", "30", "35", "40", "45", "50", "55", "60", "65", "70"] }
            T { x: 4; width: parent.width - 8; kind: "small"; wrapMode: Text.Wrap; text: "Pagal tai skaičiuojama, ar verta važiuoti iki pigesnės degalinės. Įskaičiuojamas kelias ten ir atgal, laikant, kad kelias 1,3 karto ilgesnis už tiesią liniją. T8 su įkrauta baterija kuro sunaudoja mažiau, tad gali nustatyti pats." }
            Item {
                width: parent.width; height: 96
                T { x: 4; y: 8; text: "Naudoti internetą" }
                T { x: 4; y: 42; kind: "small"; width: parent.width - 200; wrapMode: Text.Wrap; text: "Naudojamas automobilio internetas" }
                Rectangle {
                    property bool on: app.st !== null && app.st.online
                    anchors.right: parent.right; y: 16; width: 116; height: 60; radius: 30; color: on ? "#3a6590" : "#111a21"; border.width: 2; border.color: on ? app.blue : "#4a6072"
                    Rectangle { width: 44; height: 44; radius: 22; y: 8; x: parent.on ? parent.width - 52 : 8; color: parent.on ? app.ink : app.dim; Behavior on x { NumberAnimation { duration: 120 } } }
                    MouseArea { objectName: "online"; anchors.fill: parent; onClicked: app.send("online?on=" + (parent.on ? 0 : 1)) }
                }
            }
            T { visible: app.keysShown.length > 0; x: 4; text: "Nemokami raktai užsienio kainoms" }
            Repeater {
                model: app.keysShown.length
                Item {
                    property var k: app.keysShown[index]
                    width: col.width; height: 72
                    T { x: 4; y: 8; text: parent.k.where; width: parent.width - 220 }
                    T { x: 4; y: 40; kind: "small"; width: parent.width - 220; color: parent.k.have ? "#7fe7a8" : "#d8ffffff"; text: parent.k.have ? "Raktas įrašytas" : "Rakto dar nėra" }
                    Btn { objectName: "key:" + parent.k.where; anchors.right: parent.right; label: parent.k.have ? "Keisti" : "Įvesti raktą"; onClicked: app.askKey(parent.k.key, "settings") }
                }
            }
            T { visible: app.st !== null && app.st.error !== ""; width: parent.width; kind: "small"; wrapMode: Text.Wrap; color: "#ffe3a6"; text: app.st ? "Paskutinė klaida: " + app.st.error : "" }
            T {
                width: parent.width; kind: "small"; wrapMode: Text.Wrap; lineHeight: 1.15
                text: "Kuras LT " + (app.st ? app.st.version : "") + "\nLietuvos kainos atnaujinamos kiekvieną darbo dieną, todėl degalinėje kaina gali skirtis. Atstumai tiesia linija."
                    + (app.got && app.got.credit !== "" ? "\nDuomenys: " + app.got.credit + "." : "") + "\nVietovardžiai: GeoNames (CC BY 4.0). Pagal „Fuel for the Sensus“ (nis057489) ir „Weather for Sensus“ (aaayd), PolyForm Noncommercial 1.0.0."
            }
        }
    }
}
