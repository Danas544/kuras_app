package lt.volvosensus.kuras

import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Intent
import android.location.Location
import android.net.Uri
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import java.time.LocalDate
import java.util.Locale
import kotlin.concurrent.thread

/** Tas pats sąrašas telefone. Paspaudus degalinę telefonas atidaro Waze ar Google Maps. */
class MainActivity : Activity() {
    private lateinit var stulpelis: LinearLayout
    private val vieta by lazy { Vieta(this) }
    private var nustotiLaukti: (() -> Unit)? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val krastas = (16 * resources.displayMetrics.density).toInt()
        stulpelis = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(krastas, krastas, krastas, krastas) }
        setContentView(ScrollView(this).apply { fitsSystemWindows = true; addView(stulpelis) })
    }

    override fun onResume() {
        super.onResume()
        if (!vieta.leista()) {
            rodyti("Kad rastų degalines šalia, programai reikia tavo vietos. Ji niekur nesiunčiama.")
            stulpelis.addView(Button(this).apply { text = "Leisti naudoti vietą"; setOnClickListener { requestPermissions(Vieta.LEIDIMAI.toTypedArray(), 1) } })
            return
        }
        rodyti("Ieškoma vietos…")
        val cia = vieta.zinoma()
        if (cia != null) sarasas(cia) else nustotiLaukti = vieta.laukti(::sarasas)
    }

    override fun onPause() {
        nustotiLaukti?.invoke()
        super.onPause()
    }

    private fun sarasas(cia: Location) {
        thread {
            val rastos = runCatching {
                Degalines.pigiausios(Degalines.isJson(Kainos(this).naujausios(), Kuras.BENZINAS), cia.latitude, cia.longitude, LocalDate.now(), 15)
            }
            runOnUiThread {
                val r = rastos.getOrNull()
                if (r == null || r.degalines.isEmpty()) return@runOnUiThread rodyti("Šviežių kainų nėra. Patikrink internetą.")
                rodyti("95 benzinas, pigiausios" + (r.iki?.let { " iki $it km" } ?: "") + "\nAutomobilyje atidaryk „Kuras LT“ per Android Auto.\nDuomenys: LEA ir degalinių įmonės, Registrų centras (CC BY 4.0).")
                r.degalines.forEach { d ->
                    val km = String.format(Locale.ROOT, "%.1f km", d.metrai(cia.latitude, cia.longitude) / 1000).replace('.', ',')
                    stulpelis.addView(Button(this).apply { isAllCaps = false; text = "${d.kainaTekstu()}  ${d.pavadinimas}, $km\n${d.adresas}"; setOnClickListener { vesti(d) } })
                }
            }
        }
    }

    private fun vesti(d: Degaline) = try {
        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("${d.geo()}?q=" + Uri.encode("${d.plati},${d.ilgu}(${d.pavadinimas})"))))
    } catch (_: ActivityNotFoundException) {
        Toast.makeText(this, "Telefone nėra navigacijos programos", Toast.LENGTH_LONG).show()
    }

    private fun rodyti(tekstas: String) {
        stulpelis.removeAllViews()
        stulpelis.addView(TextView(this).apply { textSize = 17f; text = tekstas })
    }
}
