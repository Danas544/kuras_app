plugins { id("com.android.application") }

android {
    namespace = "lt.volvosensus.kuras"
    compileSdk = 36
    defaultConfig {
        applicationId = "lt.volvosensus.kuras"
        minSdk = 26
        targetSdk = 36
        versionCode = 1
        versionName = "0.1.0"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    // Paskutinis kainų sąrašas dedamas į pačią programą: ji veikia ir tada, kai nėra interneto.
    sourceSets["main"].assets.directories.add("build/kainos")
}

val kainuKopija = tasks.register<Copy>("kainuKopija") {
    from("../../kainos/lt.json")
    into("build/kainos")
}
tasks.named("preBuild") { dependsOn(kainuKopija) }

dependencies {
    implementation("androidx.car.app:app:1.7.0")
    implementation("androidx.car.app:app-projected:1.7.0")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")
}
