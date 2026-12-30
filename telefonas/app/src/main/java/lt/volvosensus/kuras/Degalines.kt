package lt.volvosensus.kuras

import java.time.LocalDate
import java.time.temporal.ChronoUnit
import java.util.Locale
import kotlin.math.cos
import kotlin.math.hypot
import org.json.JSONObject

/** Sąrašo raktai lt.json faile: kaina ir jos diena. */
enum class Kuras(val pavadinimas: String, val kaina: String, val diena: String) {
    BENZINAS("95 benzinas", "b", "tb"),
    DYZELINAS("Dyzelinas", "d", "td"),
}

data class Degaline(
    val pavadinimas: String, val adresas: String, val plati: Double, val ilgu: Double,
    /** eurais už litrą, kaip paskelbta */
    val kaina: Double, val diena: LocalDate,
) {
    /** Metrai tiesia linija; Lietuvos atstumams tokio tikslumo pakanka. */
    fun metrai(p: Double, i: Double) = hypot((plati - p) * 111_320, (ilgu - i) * 111_320 * cos(Math.toRadians(p)))

    fun kainaTekstu(): String = String.format(Locale.ROOT, "%.3f €", kaina).replace('.', ',')

    /** Pirmoji Google aprašyta forma: „geo:12.345,14.8767“. */
    fun geo(): String = String.format(Locale.ROOT, "geo:%.6f,%.6f", plati, ilgu)
}

/** Kas rodoma ekrane: degalinės ir atstumas, iki kurio jų ieškota (null – visoje Lietuvoje). */
data class Rinkinys(val degalines: List<Degaline>, val iki: Int?)

object Degalines {
    /** Senesnė kaina jau nebe žinia, kur pigiausia (tiek pat dienų ir Volvo programoje). */
    const val SENA_DIENU = 14L

    private val SPINDULIAI = listOf(10, 25, 50)

    fun isJson(tekstas: String, kuras: Kuras): List<Degaline> {
        val o = JSONObject(tekstas)
        require(o.getInt("format") == 1) { "nežinomas sąrašo formatas" }
        val s = o.getJSONArray("s")
        return (0 until s.length()).map(s::getJSONObject).filter { it.has(kuras.kaina) }.map {
            Degaline(
                it.getString("n"), it.getString("a"), it.getDouble("y"), it.getDouble("x"),
                it.getDouble(kuras.kaina), LocalDate.parse(it.getString(kuras.diena)),
            )
        }
    }

    /** Pigiausios netoliese: plečiama tol, kol yra iš ko rinktis. */
    fun pigiausios(visos: List<Degaline>, p: Double, i: Double, siandien: LocalDate, kiek: Int): Rinkinys {
        val tinka = sviezios(visos, siandien)
        val iki = SPINDULIAI.firstOrNull { km -> tinka.count { it.metrai(p, i) <= km * 1000 } >= 3 }
        val arti = if (iki == null) tinka.sortedBy { it.metrai(p, i) }.take(kiek) else tinka.filter { it.metrai(p, i) <= iki * 1000 }
        return Rinkinys(arti.sortedWith(compareBy({ it.kaina }, { it.metrai(p, i) })).take(kiek), iki)
    }

    fun artimiausios(visos: List<Degaline>, p: Double, i: Double, siandien: LocalDate, kiek: Int) =
        Rinkinys(sviezios(visos, siandien).sortedBy { it.metrai(p, i) }.take(kiek), null)

    private fun sviezios(visos: List<Degaline>, siandien: LocalDate) =
        visos.filter { ChronoUnit.DAYS.between(it.diena, siandien) <= SENA_DIENU }
}
