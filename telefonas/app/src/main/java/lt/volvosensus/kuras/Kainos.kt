package lt.volvosensus.kuras

import android.content.Context
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import org.json.JSONObject

/** Kainų sąrašas: iš interneto, o be jo – paskutinis gautas arba įdėtas į pačią programą. */
class Kainos(private val context: Context) {
    private val failas = File(context.filesDir, "lt.json")

    /** Kviesti ne pagrindinėje gijoje. */
    fun naujausios(): String {
        val sena = System.currentTimeMillis() - failas.lastModified() > GALIOJA_MS
        if (!failas.exists() || sena) runCatching { atsisiusti() }      // be ryšio lieka tas, kurį turime
        val turimi = listOfNotNull(runCatching { failas.readText() }.getOrNull(), idetas())
        return turimi.maxBy { runCatching { JSONObject(it).getString("date") }.getOrDefault("") }
    }

    private fun idetas() = context.assets.open("lt.json").bufferedReader().use { it.readText() }

    private fun atsisiusti() {
        val rysys = URL(ADRESAS).openConnection() as HttpURLConnection
        try {
            rysys.connectTimeout = 8_000
            rysys.readTimeout = 8_000
            check(rysys.responseCode == 200) { "atsakymas ${rysys.responseCode}" }
            val tekstas = rysys.inputStream.bufferedReader().use { it.readText() }
            check(Degalines.isJson(tekstas, Kuras.BENZINAS).isNotEmpty()) { "tuščias sąrašas" }
            val naujas = File(failas.path + ".tmp")
            naujas.writeText(tekstas)
            check(naujas.renameTo(failas)) { "nepavyko įrašyti" }
        } finally {
            rysys.disconnect()
        }
    }

    private companion object {
        const val ADRESAS = "https://raw.githubusercontent.com/Danas544/kuras_app/main/kainos/lt.json"
        const val GALIOJA_MS = 6 * 3_600_000L
    }
}
