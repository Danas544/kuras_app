// where to go: the cheapest large, whether the drive is worth it below it, and then the nearest to compare
import QtQuick 2.0

Item {
    id: p
    property bool same: app.cheap !== null && app.near !== null && app.cheap.nearest
    property bool confirmed: !app.priced && app.sure !== null && !app.sure.nearest      // the nearest may not have the fuel, this one has
    property int tall: 150
    property int below: worth.visible ? worth.y + worth.height : tall
    property bool brief: false                    // no room for the line that reckons
    height: !app.priced ? (confirmed ? tall + 96 : tall) : second.visible ? below + 96 : below
    Pick {
        objectName: "cheapest"; height: p.tall; width: parent.width; visible: app.priced
        s: app.cheap; kind: p.same ? "both" : app.cheap ? "cheap" : "none"; label: p.same ? "Pigiausia ir artimiausia" : "Pigiausia"
        empty: "Nėra šviežios kainos iki " + app.reach() + ". Nustatymuose pasirink didesnį atstumą."
    }
    Verdict { id: worth; objectName: "verdict"; visible: v !== null && !p.brief; y: p.tall + 8; width: parent.width; height: 72 }
    Pick {
        id: second
        objectName: "nearest"; visible: !(app.priced && p.same); wide: !app.priced
        y: app.priced ? p.below + 8 : 0; width: parent.width; height: app.priced ? 88 : p.tall
        s: app.near; kind: app.near ? "near" : "none"; label: "Artimiausia"
        empty: app.charging ? "Įkrovimo vietų aplink nerasta." : "Degalinių aplink nerasta."
    }
    Pick { id: sure; objectName: "confirmed"; visible: p.confirmed; wide: false; y: p.tall + 8; width: parent.width; height: 88; s: app.sure; kind: "near"; label: app.diesel ? "Artimiausia su dyzelinu" : "Artimiausia su 95" }
}
