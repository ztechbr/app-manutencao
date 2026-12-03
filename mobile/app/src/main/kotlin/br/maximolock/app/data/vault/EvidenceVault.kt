package br.maximolock.app.data.vault

import android.content.Context
import br.maximolock.app.security.KeyManager
import br.maximolock.domain.CanonicalJson
import java.io.File
import java.io.FileOutputStream

/**
 * Fotos privadas cifradas (ADR-002): grava em temporário, sincroniza e promove no mesmo volume antes da
 * transação Room. Nunca usa galeria pública nem backup pessoal.
 */
class EvidenceVault(context: Context, private val keys: KeyManager) {
    private val dir = File(context.noBackupFilesDir, "evidence").apply { mkdirs() }

    data class Stored(val id: String, val sha256: String, val size: Long)

    private fun file(id: String): File {
        require(id.matches(Regex("[0-9a-f-]{36}"))) { "id inválido" }
        return File(dir, "$id.mle")
    }

    fun put(id: String, bytes: ByteArray): Stored {
        val sha = CanonicalJson.sha256Hex(bytes)
        val target = file(id)
        val tmp = File(dir, "$id.tmp")
        FileOutputStream(tmp).use { out ->
            out.write(keys.encrypt(KeyManager.EVIDENCE_ALIAS, bytes, "$id:$sha".toByteArray()))
            out.fd.sync()
        }
        check(tmp.renameTo(target)) { "falha ao promover arquivo" }
        File(dir, "$id.sha").writeText(sha)
        return Stored(id, sha, bytes.size.toLong())
    }

    fun get(id: String): ByteArray {
        val sha = File(dir, "$id.sha").readText()
        val bytes = keys.decrypt(KeyManager.EVIDENCE_ALIAS, file(id).readBytes(), "$id:$sha".toByteArray())
        check(CanonicalJson.sha256Hex(bytes) == sha) { "hash divergente" }
        return bytes
    }

    fun exists(id: String): Boolean = file(id).exists()

    /** Arquivos sem referência no banco: quarentena para análise, nunca expurgo automático. */
    fun orphans(known: Set<String>): List<String> =
        dir.listFiles().orEmpty().filter { it.extension == "mle" && it.nameWithoutExtension !in known }
            .map { it.nameWithoutExtension } + dir.listFiles().orEmpty().filter { it.extension == "tmp" }.map { it.name }

    /** Troca de servidor sem pendências: remove cópias locais já confirmadas pelo servidor anterior. */
    fun clearAll() {
        dir.listFiles().orEmpty().forEach { it.delete() }
    }
}
