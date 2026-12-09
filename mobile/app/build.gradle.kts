// App Android nativo (ADR-001): Compose + MVVM, Room/SQLCipher (ADR-002), WorkManager (ADR-003).
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose.compiler)
    alias(libs.plugins.ksp)
}

android {
    namespace = "br.maximolock.app"
    compileSdk = libs.versions.compileSdk.get().toInt()
    defaultConfig {
        applicationId = "br.maximolock.app"
        minSdk = libs.versions.minSdk.get().toInt()
        targetSdk = libs.versions.targetSdk.get().toInt()
        versionCode = 1
        versionName = "0.1.0-mvp"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        buildConfigField("String", "API_BASE_URL", "\"https://maximolock.intranet.invalid\"")
        // ADR-010: SHA-256 da senha da TI para a tela "Servidor". Padrão = SHA-256 de TICONFIG$.
        val serverConfigSha256 = (project.findProperty("maximolock.serverConfigSha256") as String?)
            ?: "cea97c5e501e5416131da3d2d379ce493023b85fdfbd111c485ab3e2bc25fbab"
        buildConfigField("String", "SERVER_CONFIG_SHA256", "\"$serverConfigSha256\"")
        buildConfigField("String", "MODEL_VERSION", "\"nao-provisionado\"")
    }
    signingConfigs {
        // Chave interna fora do repositório (variáveis de ambiente); sem chave, release não é assinado.
        create("internal") {
            val path = System.getenv("MAXIMOLOCK_KEYSTORE")
            if (path != null) {
                storeFile = file(path)
                storePassword = System.getenv("MAXIMOLOCK_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("MAXIMOLOCK_KEY_ALIAS")
                keyPassword = System.getenv("MAXIMOLOCK_KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        debug {
            // Emulador -> API local de desenvolvimento (cleartext restrito a 10.0.2.2 no network config de debug).
            buildConfigField("String", "API_BASE_URL", "\"http://10.0.2.2:8000\"")
        }
        release {
            isMinifyEnabled = false
            isDebuggable = false
            if (System.getenv("MAXIMOLOCK_KEYSTORE") != null) signingConfig = signingConfigs.getByName("internal")
        }
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }
    testOptions { unitTests.isReturnDefaultValues = true }
}

ksp { arg("room.schemaLocation", "$projectDir/schemas") }

dependencies {
    implementation(project(":domain"))
    implementation(libs.compose.ui)
    implementation(libs.compose.foundation)
    implementation(libs.compose.material3)
    implementation(libs.activity.compose)
    implementation(libs.lifecycle.viewmodel.compose)
    implementation(libs.lifecycle.runtime.compose)
    implementation(libs.room.runtime)
    implementation(libs.room.ktx)
    ksp(libs.room.compiler)
    implementation(libs.work.runtime)
    implementation(libs.sqlite)
    implementation(libs.sqlcipher)
    implementation(libs.camera.camera2)
    implementation(libs.camera.lifecycle)
    implementation(libs.camera.view)
    implementation(libs.coroutines.android)
    testImplementation(libs.junit)
    testImplementation(libs.orgjson)
    androidTestImplementation(libs.test.ext)
    androidTestImplementation(libs.test.runner)
    androidTestImplementation(libs.room.testing)
    androidTestImplementation(libs.compose.ui.test.junit4)
    debugImplementation(libs.compose.ui.test.manifest)
}
