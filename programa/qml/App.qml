// the app: asks the service, keeps what the screens show, and says which screen that is
import QtQuick 2.0

Item {
    id: app
    property string base: "http://127.0.0.1:47199/api/"
    property bool tile: false                     // the half screen
    property bool onScreen: true
    signal fullScreenAsked()

    // the colours: a road at night, and what is lit beside it
    property color ink: "#f3f6f7"
    property color dim: "#a9b8c3"
    property color card: "#243340"
    property color pressed: "#3a5165"
    property color good: "#5fd39a"
    property color warm: "#f3c25b"
    property color dear: "#f2a285"
    property color blue: "#6bb3f7"

    property string tab: "Prices"                 // the file of what full screen shows: Prices, Around, Favourites, Discounts
    property int favs: 0                          // so many at the start of the list are favourites
    property var chains: []
    property bool stars: false                    // the stations have numbers that last, so that favourites can be kept
    property var far: []                          // the list for the wide map, and out to where
    property int farKm: 0
    property var queue: []                        // discounts that the service has not been told yet
    property bool telling: false
    property real low: 0                          // the cheapest and the dearest price of the list
    property real high: 0
    property real newestAt: 0                     // the day of the newest price, and in words
    property string newest: ""
    property var keysShown: { var out = [], i; if (st) for (i = 0; i < st.keys.length; i++) if (st.keys[i].have || st.keys[i].key === st.key_here) out.push(st.keys[i]); return out }
    onLtChanged: if (!lt && tab === "Discounts") tab = "Prices"
    onChargingChanged: if (charging && (tab === "Discounts" || tab === "Favourites")) tab = "Prices"
    onStarsChanged: if (!stars && tab === "Favourites") tab = "Prices"
    onStampChanged: if (tab === "Discounts") readChains()

    property var st: null                         // the service's state, null until it answers
    property var got: null                        // the stations, as the service sorted and marked them
    property var items: []
    property var near: null
    property var cheap: null
    property var sure: null                       // without prices: the nearest that is known to sell the fuel
    property var best: null                       // where a fill costs least, the drive counted
    property var base_: null                      // what that is compared with: the nearest that has a price
    property var chosen: null                     // the station to navigate to, while that is asked
    property var filling: null                    // the station where it was just filled up, while that is written down
    property bool byWaze: true                    // which app of the phone the code on the screen is for
    property int going: 0                         // how often to look yet whether the car's navigation took it
    property int stamp: 0
    property double now: 0
    property int silent: 0                        // how often the service did not answer
    property string page: ""                      // "" the stations; search, settings, key
    property string keyFor: ""                    // whose key is asked for
    property string keyBack: ""                   // the page to go back to from there
    property bool refreshing: false
    property int tries: 0
    property string toast: ""

    property string version_: "0.5.0"             // as in app.conf; the service may still be the one of before an update
    property bool old_: st !== null && st.version !== version_

    property bool lt: st !== null && st.cc === "LT"      // our own list: one price a day, no 98
    property bool charging: st !== null && st.settings.mode === "charge"
    property bool diesel: st !== null && !charging && st.settings.grade === "diesel"
    property bool priced: got !== null && got.priced
    property bool aki: got !== null && got.aki
    property bool ready_: st !== null && st.online && st.known && got !== null && got.loaded
    property bool miles: st !== null && (st.settings.unit === "mi" || (st.settings.unit === "auto" && st.miles))
    property string fuelName: charging ? "Įkrovimo vietos" : diesel ? "Dyzelinas" : aki ? "Benzinas 91+" : st && st.settings.grade === "98" && !lt && !(got && got.no98) ? "98 benzinas" : "95 benzinas"

    function price(p) { return !p ? "" : got.currency === "AUD" ? (p / 10).toFixed(1) : (p / 1000).toFixed(3).replace(".", got.currency === "EUR" ? "," : ".") }
    function priceUnit() { return !got ? "" : got.currency === "AUD" ? "c/L" : got.currency === "EUR" ? "€/l" : got.currency + "/L" }
    function distance(m) {
        if (miles) { var mi = m / 1609.344; return (mi < 10 ? mi.toFixed(1) : Math.round(mi)) + " mi" }
        return m < 1000 ? Math.round(m / 50) * 50 + " m" : m < 10000 ? (m / 1000).toFixed(1).replace(".", ",") + " km" : Math.round(m / 1000) + " km"
    }
    function way(s) { return ["į šiaurę", "į šiaurės rytus", "į rytus", "į pietryčius", "į pietus", "į pietvakarius", "į vakarus", "į šiaurės vakarus"][(Math.round(Math.atan2(s.east, s.north) / Math.PI * 4) + 8) % 8] }
    function ago(t) {
        var a = now - t
        return a < 90 ? "ką tik" : a < 3600 ? "prieš " + Math.round(a / 60) + " min." : a < 129600 ? "prieš " + Math.round(a / 3600) + " val." : "prieš " + Math.round(a / 86400) + " d."
    }
    function cents(t) { return (t / 10).toFixed(t % 10 ? 1 : 0).replace(".", ",") + " ct" }
    // green for the cheaper prices of the list, reddish for the dear ones
    function heat(p) { var k = high > low ? (p - low) / (high - low) : 0.5; return k < 0.2 ? good : k > 0.75 ? dear : ink }
    // the same station in the newest list: its star or its discount may have changed
    function fresh(s) { for (var i = 0; s && i < items.length; i++) if (items[i].lat === s.lat && items[i].lon === s.lon && items[i].name === s.name) return items[i]; return s }
    // what the open station is after a change; a far one that is no favourite any more is not in the list to be looked up
    function changed(what) { var o = {}, k; for (k in chosen) o[k] = chosen[k]; for (k in what) o[k] = what[k]; chosen = o }
    function favourite(s) {
        if (!s || !s.id) return
        var on = !s.fav
        send("favourite?id=" + s.id + "&on=" + (on ? 1 : 0), function (r) { if (r && r.ok && chosen && chosen.id === s.id) changed({ fav: on }) })
    }
    // one at a time and in order, however quickly the button is touched; of the same chain only the last
    function discount(chain, off) {
        if (queue.length && queue[queue.length - 1].chain === chain) queue[queue.length - 1].off = off
        else queue.push({ chain: chain, off: off })
        if (!telling) tell()
    }
    function tell() {
        telling = queue.length > 0
        if (!telling) { readChains(); return }
        var d = queue.shift()
        send("discount?chain=" + encodeURIComponent(d.chain) + "&off=" + d.off, function (r) {
            if (r && r.ok && chosen && chosen.name === d.chain && chosen.price) { var full = chosen.price + chosen.off; changed({ off: d.off < full ? d.off : 0, price: d.off < full ? full - d.off : full }) }
            tell()
        })
    }
    function readFar(km) { request("GET", "stations?km=" + km, function (g) { if (g) { far = g.items; farKm = km } }) }
    function readChains() { request("GET", "chains", function (r) { if (r) chains = r.chains }) }
    function day(t) {
        var d = new Date(t * 1000), of = ["sausio", "vasario", "kovo", "balandžio", "gegužės", "birželio", "liepos", "rugpjūčio", "rugsėjo", "spalio", "lapkričio", "gruodžio"]
        return of[d.getUTCMonth()] + " " + d.getUTCDate() + " d."
    }
    // what is worth knowing of a station, in few words
    function about(s) {
        if (!s) return ""
        if (s.open === 2) return "Dabar uždaryta"
        if (charging) return s.info !== "" ? s.info : "Jungtys nežinomos"
        if (!priced) return got.diesel ? (s.premium ? "Yra dyzelino" : "Dyzelinas nepatvirtintas") : s.premium ? "Yra 95 benzino" : "95 benzinas nepatvirtintas"
        if (!s.price) return "Kaina nepaskelbta"
        if (lt) return s.when && day(s.when) !== day(newestAt) ? day(s.when) + " kaina" : ""
        return (got.diesel ? (s.grade === 2 ? "Gerinamas dyzelinas" : "Dyzelinas") : s.grade + " benzinas") + (s.when ? ", " + ago(s.when) : "")
    }
    // why there is no cheapest; "" when there is one
    function noPrices() {
        if (old_) return "Perkrauk automobilio ekraną, kad atnaujinimas baigtųsi."
        if (!got || charging) return charging ? "Įkrovimas: tik vietos, be kainų" : ""
        if (got.lacking !== "") return "Čia kainoms reikia nemokamo rakto. Paliesk ir įvesk."
        if (!priced && keyWrong()) return "Raktas nepriimtas. Paliesk ir pakeisk."
        if (!priced) return st && st.error !== "" ? "Kainų gauti nepavyko. Rodomos artimiausios." : "Šioje vietoje kainų nėra. Rodomos artimiausios."
        if (got.no98) return "98 benzino kainų čia nėra. Rodomas 95."
        return cheap === null ? "Nėra šviežios kainos iki " + reach() : ""
    }
    function keyWrong() { return st !== null && !old_ && st.key_here !== "" && st.error.indexOf("accept") >= 0 }
    function keyWanted() { return st !== null && !old_ && st.key_here !== "" && !charging && ((got !== null && got.lacking !== "") || keyWrong()) }
    function keyInfo(k) { if (st) for (var i = 0; i < st.keys.length; i++) if (st.keys[i].key === k) return st.keys[i]; return null }
    function askKey(k, back) { keyFor = k; keyBack = back; page = "key" }
    function navigate(s) { chosen = null; if (s) send("go?lat=" + s.lat + "&lon=" + s.lon, function (r) { if (r && r.ok) going = 8 }) }
    // the station's place and nothing else; the phone opens the app when it has it, and a web page when not
    function phoneLink(s) {
        var to = (s.lat / 1000000).toFixed(5) + "," + (s.lon / 1000000).toFixed(5)
        return byWaze ? "https://waze.com/ul?ll=" + to + "&navigate=yes" : "https://www.google.com/maps/dir/?api=1&destination=" + to
    }
    function arrived() {
        if (!going || !st) return
        if (st.nav === "waiting" && --going > 0) return
        going = 0
        say(st.nav === "sent" ? "Nusiųsta į automobilio navigaciją" : "Automobilio navigacija nepriėmė")
    }
    function money(t) { var v = (Math.abs(t) / 1000).toFixed(2); return got.currency === "AUD" ? "$" + v : got.currency === "EUR" ? v.replace(".", ",") + " €" : v + " " + got.currency }
    // is the cheapest worth the drive? null when there is nothing to compare
    function verdict() {
        if (!priced || !cheap || !base_ || !best || cheap.base) return null
        var fill = "pilant " + st.settings.fill + " l", other = !best.cheapest && !best.base ? "Pigiausia išeina: " + best.name + ", " + distance(best.m) : ""
        if (cheap.saves <= 0) return { yes: false, to: other !== "" ? best : null, head: "Iki pigiausios važiuoti neverta", text: other !== "" ? other + ", sutaupysi " + money(best.saves) : "Išeitų " + money(cheap.saves) + " brangiau " + fill + ", įskaičius kurą kelionei" }
        if (other !== "") return { yes: false, to: best, head: "Labiausiai apsimoka " + best.name + ": sutaupysi " + money(best.saves), text: "Iki jos " + distance(best.m) + ". Pigiausia sutaupytų " + money(cheap.saves) }
        if (cheap.saves < 1000) return { yes: false, to: null, head: "Iki pigiausios važiuoti beveik neverta", text: "Sutaupysi tik " + money(cheap.saves) + " " + fill + ", atskaičius kurą kelionei" }
        return { yes: true, to: cheap, head: "Iki pigiausios verta: sutaupysi " + money(cheap.saves), text: "Palyginti su artimiausia, " + fill + ", atskaičius kurą ten ir atgal" }
    }
    function reach() { return st ? distance(st.settings.radius * 1000) : "" }

    // ---- the service

    function request(method, path, done) {
        var xhr = new XMLHttpRequest()
        xhr.onreadystatechange = function () {
            if (xhr.readyState !== 4) return
            var o = null
            try { o = JSON.parse(xhr.responseText) } catch (e) { o = null }
            if (done) done(o)
        }
        xhr.open(method, base + path)
        xhr.send()
    }
    function send(path, done) {
        request("POST", path, function (r) { if (r && !r.ok) app.say(words(r.error)); poll(); if (done) done(r) })
    }
    function poll() {
        request("GET", "state", function (s) {
            if (!s) { silent++; return }
            silent = 0
            now = s.now
            st = s
            arrived()
            if (s.stamp !== stamp) fetch()
            if (refreshing && s.tries !== tries) { refreshing = false; if (s.error !== "") say(reason()) }
        })
    }
    function fetch() {
        request("GET", "stations", function (g) {
            if (!g) return
            var n = null, c = null, s = null, b = null, a = null, i
            for (i = 0; i < g.items.length; i++) { if (g.items[i].nearest) n = g.items[i]; if (g.items[i].cheapest) c = g.items[i]; if (g.items[i].sure) s = g.items[i]; if (g.items[i].best) b = g.items[i]; if (g.items[i].base) a = g.items[i] }
            var lo = 0, hi = 0, late = 0, f = 0, numbered = false
            for (i = 0; i < g.items.length; i++) {
                var x = g.items[i]
                if (x.fav) f++
                if (x.id) numbered = true
                if (x.when > late) late = x.when
                if (x.price && x.m <= st.settings.radius * 1000) { if (!lo || x.price < lo) lo = x.price; if (x.price > hi) hi = x.price }
            }
            if (g.items.length) stars = numbered
            low = lo; high = hi; favs = f; newestAt = late; newest = !late ? "" : day(late) === day(Date.now() / 1000) ? "Šiandienos kainos" + (late % 86400 ? ", " + Qt.formatTime(new Date(late * 1000), "HH:mm") : "") : day(late) + " kainos"
            got = g; near = n; cheap = c; sure = s; best = b; base_ = a; stamp = g.stamp; items = g.items
        })
    }
    function reason() {
        if (!st || st.error === "") return ""
        if (st.error.indexOf("clock") >= 0) return "Nepavyko saugus ryšys. Ar automobilio data teisinga?"
        if (st.error.indexOf("Cannot reach") >= 0) return "Nėra ryšio"
        return words(st.error)
    }
    function words(e) {
        var all = [["40 favourites", "Jau yra 40 mėgstamų degalinių. Pirma kurią nors išimk."], ["40 discounts", "Jau yra 40 nuolaidų. Pirma kurią nors nuimk."], ["could not be saved", "Išsaugoti nepavyko."], ["not a fill", "Patikrink litrus ir sumą."], ["does not fit", "Rida labai skiriasi nuo praeitos. Jei teisinga, spausk „Įrašyti“ dar kartą."], ["date is wrong", "Automobilio data neteisinga, todėl neįrašyta."], ["no longer in the list", "Šios degalinės sąraše nebėra."],
            ["cannot be remembered", "Šios vietos įsiminti negalima."], ["may not go online", "Internetas programai išjungtas nustatymuose."], ["only letters, digits", "Rakte gali būti tik raidės, skaičiai ir brūkšneliai."], ["key is not complete", "Raktas nepilnas."], ["list is empty", "Kainų sąrašas tuščias."], ["not complete", "Atsakymas gautas ne visas."]]
        for (var i = 0; i < all.length; i++) if (e.indexOf(all[i][0]) >= 0) return all[i][1]
        return e
    }
    function refresh() { if (refreshing || !st) return; refreshing = true; tries = st.tries; send("refresh", function (r) { if (!r || !r.ok) refreshing = false }) }
    function say(text) { toast = text; toastTime.restart() }

    Timer { interval: app.ready_ && !app.going && !app.st.busy && !app.refreshing ? 2000 : 1000; repeat: true; triggeredOnStart: true; running: app.onScreen; onTriggered: app.poll() }
    Timer { id: toastTime; interval: 5000; onTriggered: app.toast = "" }

    // ---- the screens

    Loader { anchors.fill: parent; visible: app.page === ""; source: !app.st ? "" : !app.ready_ ? "Welcome.qml" : app.tile ? "Half.qml" : "Full.qml" }
    Loader { anchors.fill: parent; source: app.page === "search" ? "Search.qml" : app.page === "settings" ? "Settings.qml" : app.page === "key" ? "Key.qml" : "" }

    Loader { anchors.fill: parent; source: app.chosen && !app.filling && app.page === "" ? "Go.qml" : "" }
    Loader { anchors.fill: parent; source: app.filling && app.page === "" ? "Fill.qml" : "" }

    T {
        visible: !app.st; anchors.centerIn: parent; width: parent.width - 80; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap
        text: app.silent < 15 ? "Paleidžiama..." : "Programa neatsako. Uždaryk ją ir atidaryk iš naujo."
    }
    Rectangle {
        visible: app.toast !== ""; anchors.horizontalCenter: parent.horizontalCenter; y: app.chosen ? 20 : parent.height - height - 20      // not over the buttons of an open station
        width: Math.min(parent.width - 40, said.implicitWidth + 56); height: said.height + 32; radius: 16; color: "#f03a5165"
        T { id: said; anchors.centerIn: parent; width: Math.min(implicitWidth, app.width - 96); wrapMode: Text.Wrap; maximumLineCount: 3; horizontalAlignment: Text.AlignHCenter; text: app.toast }
        MouseArea { anchors.fill: parent; onClicked: app.toast = "" }
    }
}
