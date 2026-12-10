package br.maximolock.domain

import java.security.MessageDigest

/**
 * Senha da TI que libera a tela "Servidor" (ADR-026). O app guarda só o SHA-256 em hexadecimal, definido no build;
 * a comparação é em tempo constante. Após [MAX_FAILURES] erros seguidos, novas tentativas ficam bloqueadas por
 * [LOCK_MILLIS]. Não protege contra quem tem o APK: é uma barreira contra troca acidental pelo operador.
 */
class AdminPassword(expectedSha256Hex: String, private val clock: () -> Long = System::currentTimeMillis) {
    private val expected: ByteArray = hexToBytes(expectedSha256Hex.trim().lowercase())
    private var failures = 0
    private var lockedUntil = 0L

    sealed interface Result {
        data object Ok : Result
        data class Wrong(val remaining: Int) : Result
        data class Locked(val seconds: Long) : Result
    }

    fun check(input: String): Result {
        val now = clock()
        if (now < lockedUntil) return Result.Locked((lockedUntil - now + 999) / 1000)
        val actual = MessageDigest.getInstance("SHA-256").digest(input.toByteArray(Charsets.UTF_8))
        if (MessageDigest.isEqual(actual, expected)) {
            failures = 0
            return Result.Ok
        }
        failures++
        if (failures >= MAX_FAILURES) {
            failures = 0
            lockedUntil = now + LOCK_MILLIS
            return Result.Locked(LOCK_MILLIS / 1000)
        }
        return Result.Wrong(MAX_FAILURES - failures)
    }

    companion object {
        const val MAX_FAILURES = 5
        const val LOCK_MILLIS = 60_000L

        /** SHA-256 de `TICONFIG$`, a senha padrão. Trocar por build: `-Pmaximolock.serverConfigSha256=<hex>`. */
        const val DEFAULT_SHA256 = "cea97c5e501e5416131da3d2d379ce493023b85fdfbd111c485ab3e2bc25fbab"

        private fun hexToBytes(hex: String): ByteArray {
            require(hex.length == 64 && hex.all { it in '0'..'9' || it in 'a'..'f' }) { "SHA-256 inválido" }
            return ByteArray(32) { hex.substring(it * 2, it * 2 + 2).toInt(16).toByte() }
        }
    }
}
