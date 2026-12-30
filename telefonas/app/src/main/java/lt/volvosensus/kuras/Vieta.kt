package lt.volvosensus.kuras

import android.Manifest.permission.ACCESS_COARSE_LOCATION
import android.Manifest.permission.ACCESS_FINE_LOCATION
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager.PERMISSION_GRANTED
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Looper

/** Telefono vieta. Niekur nesiunčiama: atstumai skaičiuojami čia pat. */
class Vieta(private val context: Context) {
    private val valdiklis = context.getSystemService(LocationManager::class.java)

    fun leista() = context.checkSelfPermission(ACCESS_FINE_LOCATION) == PERMISSION_GRANTED

    /** Paskutinė žinoma, jei ji ne senesnė nei dvi minutės. */
    @SuppressLint("MissingPermission")
    fun zinoma(): Location? = if (!leista()) null else saltiniai().mapNotNull(valdiklis::getLastKnownLocation)
        .filter { System.currentTimeMillis() - it.time < 120_000 }.maxByOrNull { it.time }

    /** Praneša pirmą gautą vietą; grąžina, kaip nustoti laukti. */
    @SuppressLint("MissingPermission")
    fun laukti(gauta: (Location) -> Unit): () -> Unit {
        lateinit var klausytojas: LocationListener
        klausytojas = object : LocationListener {
            override fun onLocationChanged(vieta: Location) { valdiklis.removeUpdates(this); gauta(vieta) }
            override fun onProviderDisabled(provider: String) = Unit      // iki Android 11 šie du neturi numatyto kūno
            override fun onProviderEnabled(provider: String) = Unit
            @Deprecated("Senesniems Android") override fun onStatusChanged(p: String?, s: Int, e: android.os.Bundle?) = Unit
        }
        saltiniai().forEach { valdiklis.requestLocationUpdates(it, 1_000L, 0f, klausytojas, Looper.getMainLooper()) }
        return { valdiklis.removeUpdates(klausytojas) }
    }

    private fun saltiniai() = valdiklis.getProviders(true).filter { it != LocationManager.PASSIVE_PROVIDER }

    companion object { val LEIDIMAI = listOf(ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION) }
}
