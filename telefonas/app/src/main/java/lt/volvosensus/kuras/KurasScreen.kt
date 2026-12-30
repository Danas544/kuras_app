package lt.volvosensus.kuras

import android.content.Intent
import android.location.Location
import android.net.Uri
import android.text.SpannableString
import android.text.Spanned
import android.util.Log
import androidx.car.app.CarContext
import androidx.car.app.CarToast
import androidx.car.app.HostException
import androidx.car.app.Screen
import androidx.car.app.constraints.ConstraintManager
import androidx.car.app.model.Action
import androidx.car.app.model.ActionStrip
import androidx.car.app.model.CarColor
import androidx.car.app.model.CarLocation
import androidx.car.app.model.Distance
import androidx.car.app.model.DistanceSpan
import androidx.car.app.model.ItemList
import androidx.car.app.model.MessageTemplate
import androidx.car.app.model.Metadata
import androidx.car.app.model.Place
import androidx.car.app.model.PlaceListMapTemplate
import androidx.car.app.model.PlaceMarker
import androidx.car.app.model.Row
import androidx.car.app.model.Template
import androidx.lifecycle.DefaultLifecycleObserver
import androidx.lifecycle.LifecycleOwner
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import kotlin.concurrent.thread

/**
 * Degalinių sąrašas ant žemėlapio. Paspaudus degalinę Android Auto atidaro navigaciją (Waze ar Google Maps) su maršrutu į ją.
 *
 * Android Auto riboja, kiek kartų programa gali pakeisti ekrano turinį. Todėl sąrašas pats nesikeičia: jis perskaičiuojamas
 * tik paspaudus atnaujinimo mygtuką, o kitas kuras ar tvarka atidaromi kaip naujas ekranas, iš kurio grįžtama atgal.
 */
class KurasScreen(carContext: CarContext, private val kuras: Kuras, private val artimiausios: Boolean, private val pirmas: Boolean) : Screen(carContext) {
    private val vieta = Vieta(carContext)
    private var cia: Location? = null
    private var visos: List<Degaline>? = null
    private var klaida = false
    private var nustotiLaukti: (() -> Unit)? = null

    init {
        lifecycle.addObserver(object : DefaultLifecycleObserver {
            override fun onCreate(owner: LifecycleOwner) = gauti()
            override fun onDestroy(owner: LifecycleOwner) { nustotiLaukti?.invoke() }
        })
    }

    private fun gauti() {
        klaida = false
        if (vieta.leista()) {
            nustotiLaukti?.invoke()
            cia = vieta.zinoma()
            if (cia == null) nustotiLaukti = vieta.laukti { cia = it; invalidate() }
        }
        thread {
            val gauta = runCatching { Degalines.isJson(Kainos(carContext).naujausios(), kuras) }.onFailure { Log.w(ZYME, "sąrašas", it) }
            carContext.mainExecutor.execute { visos = gauta.getOrNull(); klaida = gauta.isFailure; invalidate() }
        }
    }

    override fun onGetTemplate(): Template {
        if (!vieta.leista()) return leidimoPrasymas()
        if (klaida) return zinute("Kainų sąrašo perskaityti nepavyko.", "Bandyti dar kartą") { gauti(); invalidate() }
        val cia = cia
        val visos = visos
        val sablonas = PlaceListMapTemplate.Builder().setHeaderAction(if (pirmas) Action.APP_ICON else Action.BACK).setCurrentLocationEnabled(true)
        if (cia == null || visos == null) return sablonas.setTitle("${kuras.pavadinimas}: ieškoma…").setLoading(true).build()

        val kiek = carContext.getCarService(ConstraintManager::class.java).getContentLimit(ConstraintManager.CONTENT_LIMIT_TYPE_PLACE_LIST)
        val rinkti = if (artimiausios) Degalines::artimiausios else Degalines::pigiausios
        val rastos = rinkti(visos, cia.latitude, cia.longitude, LocalDate.now(), kiek)
        if (rastos.degalines.isEmpty()) return zinute("Šviežių kainų nėra. Patikrink, ar telefone veikia internetas.", "Bandyti dar kartą") { gauti(); invalidate() }

        val sarasas = ItemList.Builder()
        rastos.degalines.forEachIndexed { n, d -> sarasas.addItem(eilute(d, n + 1, cia)) }
        val kas = if (artimiausios) "artimiausios" else "pigiausios" + (rastos.iki?.let { " iki $it km" } ?: "")
        sablonas.setTitle("${kuras.pavadinimas}, $kas").setItemList(sarasas.build())
        if (pirmas) sablonas.setActionStrip(
            ActionStrip.Builder()
                .addAction(mygtukas("Artimiausios") { atidaryti(kuras, true) })
                .addAction(mygtukas("Dyzelinas") { atidaryti(Kuras.DYZELINAS, false) })
                .build(),
        )
        if (carContext.carAppApiLevel >= 5) sablonas.setOnContentRefreshListener { gauti(); invalidate() }
        return sablonas.build()
    }

    private fun eilute(d: Degaline, numeris: Int, cia: Location): Row {
        val km = d.metrai(cia.latitude, cia.longitude) / 1000
        val apie = SpannableString("  · ${d.adresas}")
        apie.setSpan(DistanceSpan.create(Distance.create(km, Distance.UNIT_KILOMETERS_P1)), 0, 1, Spanned.SPAN_INCLUSIVE_INCLUSIVE)
        val zenklas = PlaceMarker.Builder().setLabel(numeris.toString()).setColor(if (numeris == 1) CarColor.GREEN else CarColor.BLUE).build()
        return Row.Builder()
            .setTitle("${d.kainaTekstu()}  ${d.pavadinimas}")
            .addText(apie)
            .addText("${d.diena.format(DIENA)} kaina")
            .setOnClickListener { vesti(d) }
            .setMetadata(Metadata.Builder().setPlace(Place.Builder(CarLocation.create(d.plati, d.ilgu)).setMarker(zenklas).build()).build())
            .build()
    }

    /** Kurią navigaciją atidaryti, sprendžia Android Auto: programai konkrečios nurodyti neleidžiama. */
    private fun vesti(d: Degaline) {
        try {
            carContext.startCarApp(Intent(CarContext.ACTION_NAVIGATE, Uri.parse(d.geo())))
        } catch (e: HostException) {
            Log.w(ZYME, "navigacija", e)
            CarToast.makeText(carContext, "Navigacijos atidaryti nepavyko", CarToast.LENGTH_LONG).show()
        }
    }

    private fun atidaryti(kitas: Kuras, arti: Boolean) = screenManager.push(KurasScreen(carContext, kitas, arti, pirmas = false))

    private fun leidimoPrasymas() = zinute("Kad rastų degalines šalia, programai reikia tavo vietos. Leidimą patvirtink telefone. Vieta niekur nesiunčiama.", "Leisti telefone") {
        carContext.requestPermissions(Vieta.LEIDIMAI) { leista, _ -> if (leista.isNotEmpty()) { gauti(); invalidate() } }
    }

    private fun zinute(tekstas: String, mygtukas: String, daryti: () -> Unit) =
        MessageTemplate.Builder(tekstas).setTitle("Kuras LT").setHeaderAction(if (pirmas) Action.APP_ICON else Action.BACK).addAction(mygtukas(mygtukas, daryti)).build()

    private fun mygtukas(tekstas: String, daryti: () -> Unit) = Action.Builder().setTitle(tekstas).setOnClickListener(daryti).build()

    private companion object {
        const val ZYME = "KurasLT"
        val DIENA: DateTimeFormatter = DateTimeFormatter.ofPattern("MM-dd")
    }
}
