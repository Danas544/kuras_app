package lt.volvosensus.kuras

import java.io.File
import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DegalinesTest {
    private val siandien = LocalDate.of(2026, 12, 30)
    private fun d(vardas: String, p: Double, i: Double, kaina: Double, senumas: Long = 0) = Degaline(vardas, "Gatvė 1", p, i, kaina, siandien.minusDays(senumas))

    private val vilnius = listOf(
        d("Arti", 54.688, 25.280, 1.799), d("Pigi", 54.710, 25.300, 1.599), d("Vidutinė", 54.700, 25.250, 1.650),
        d("Sena", 54.690, 25.270, 1.399, senumas = 20), d("Kaunas", 54.899, 23.900, 1.549),
    )

    @Test fun pigiausiosNetoliese() {
        val r = Degalines.pigiausios(vilnius, 54.6872, 25.2797, siandien, 6)
        assertEquals(listOf("Pigi", "Vidutinė", "Arti"), r.degalines.map { it.pavadinimas })
        assertEquals(10, r.iki)
    }

    @Test fun artimiausiosPagalAtstuma() =
        assertEquals("Arti", Degalines.artimiausios(vilnius, 54.6872, 25.2797, siandien, 6).degalines.first().pavadinimas)

    @Test fun kaiAplinkTuscia() {
        val r = Degalines.pigiausios(vilnius, 56.3, 21.1, siandien, 2)
        assertNull(r.iki)
        assertEquals(2, r.degalines.size)
    }

    @Test fun kainaIrVietaTekstu() {
        assertEquals("1,559 €", d("a", 54.1, 25.2, 1.559).kainaTekstu())
        assertEquals("geo:54.100000,25.200000", d("a", 54.1, 25.2, 1.559).geo())
    }

    @Test fun atstumasVilniusKaunas() = assertEquals(92_000.0, d("a", 54.6872, 25.2797, 1.0).metrai(54.8985, 23.9036), 2_000.0)

    @Test fun tikrasSarasas() {
        val tekstas = File("../../kainos/lt.json").readText()
        for (k in Kuras.entries) {
            val visos = Degalines.isJson(tekstas, k)
            assertTrue("per mažai: ${visos.size}", visos.size > 500)
            assertTrue(visos.all { it.kaina in 0.8..3.5 && it.plati in 53.8..56.5 && it.ilgu in 20.9..26.9 && it.pavadinimas.isNotBlank() })
        }
    }
}
