// what to look for: a grade of petrol, diesel, or chargers
import QtQuick 2.0

Bar {
    property var grades: app.aki || app.lt ? ["95", "diesel"] : ["95", "98", "diesel"]
    names: app.aki ? ["Benzinas 91+", "Dyzelinas", "Įkrovimas"] : app.lt ? ["95 benzinas", "Dyzelinas", "Įkrovimas"] : ["95 benzinas", "Tik 98", "Dyzelinas", "Įkrovimas"]
    chosen: app.charging ? names.length - 1 : app.st ? Math.max(0, grades.indexOf(app.st.settings.grade)) : 0
    onPicked: {
        if (which === names.length - 1) app.send("set?key=mode&value=charge")
        else { app.send("set?key=grade&value=" + grades[which]); if (app.charging) app.send("set?key=mode&value=fuel") }
    }
}
