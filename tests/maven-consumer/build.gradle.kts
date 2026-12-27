import org.gradle.api.artifacts.component.ModuleComponentIdentifier

plugins {
    id("com.android.application") version "8.12.3" apply false
    kotlin("android") version "2.2.20" apply false
    kotlin("jvm") version "2.2.20" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.2.20" apply false
}

val qrVersion = providers.gradleProperty("qrVersion").get()
val expected = mapOf(
    "android-compose" to setOf("dalma-qr-compose", "dalma-qr-android-view", "dalma-qr-core-android"),
    "android-view" to setOf("dalma-qr-android-view", "dalma-qr-core-android"),
    "jvm-core" to setOf("dalma-qr-core-jvm"),
)

subprojects {
    val required = expected.getValue(name)
    val runtime = if (name == "jvm-core") "runtimeClasspath" else "debugRuntimeClasspath"
    val graph = configurations
    tasks.register("checkQrGraph") {
        doLast {
            val modules = graph.getByName(runtime).incoming.resolutionResult.allComponents
                .mapNotNull { it.id as? ModuleComponentIdentifier }
                .filter { it.module.startsWith("dalma-qr-") }
            check(modules.all { it.group == "io.github.eugeneponomarev" && it.version == qrVersion }) {
                "Unexpected QR coordinates: $modules"
            }
            val actual = modules.map { it.module }.toSet() - "dalma-qr-core"
            check(actual == required) { "Expected $required, resolved $modules" }
            println("Verified $runtime: $modules")
        }
    }
}

tasks.register("verifyConsumers") {
    dependsOn(":jvm-core:run", ":android-view:assembleDebug", ":android-compose:assembleDebug")
    dependsOn(subprojects.map { "${it.path}:checkQrGraph" })
}
