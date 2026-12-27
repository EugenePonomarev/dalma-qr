pluginManagement {
    repositories {
        google()
        // Prefer Google's Central mirror on hosted CI. Keep Central for missing artifacts.
        if (System.getenv("GITHUB_ACTIONS") == "true") {
            maven {
                name = "GoogleCentralMirror"
                url = uri("https://maven-central.storage-download.googleapis.com/maven2/")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositories {
        google()
        // Prefer Google's Central mirror on hosted CI. Keep Central for missing artifacts.
        if (System.getenv("GITHUB_ACTIONS") == "true") {
            maven {
                name = "GoogleCentralMirror"
                url = uri("https://maven-central.storage-download.googleapis.com/maven2/")
            }
        }
        mavenCentral()
    }
}

rootProject.name = "dalma-qr"
include(":dalma-qr-core")
include(":dalma-qr-android-view")
include(":dalma-qr-compose")
include(":dalma-qr-web")
include(":gallery-generator")
project(":gallery-generator").projectDir = file("tools/gallery-generator")