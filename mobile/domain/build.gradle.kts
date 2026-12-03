// Domínio puro (sem Android): mesmas regras e vetores de contracts/fixtures (princípio X).
plugins { alias(libs.plugins.kotlin.jvm) }

kotlin { jvmToolchain(21) }

dependencies {
    testImplementation(libs.junit)
    testImplementation(libs.orgjson)
}

tasks.test {
    systemProperty("contracts.dir", rootProject.projectDir.resolve("../contracts/fixtures").absolutePath)
}
