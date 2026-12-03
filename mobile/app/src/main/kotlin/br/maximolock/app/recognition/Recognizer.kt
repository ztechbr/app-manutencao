package br.maximolock.app.recognition

import android.content.Context

/** Leitura bruta por campo; nunca confirma valores (princípio III). */
data class RecognitionResult(
    val status: Status,
    val fields: Map<String, String> = emptyMap(),
    val modelVersion: String,
) {
    enum class Status { OK, MODELO_NAO_PROVISIONADO, FALHA }
}

/** Porta de reconhecimento embarcado (ADR-006). Sem fallback remoto: o app nunca chama o OCR do servidor. */
interface Recognizer {
    suspend fun read(image: ByteArray): RecognitionResult
}

/**
 * Modelo, dicionário e pipeline são artefatos versionados e pré-instalados. Sem artefato homologado
 * (hash e licença registrados) o reconhecimento informa a situação e a entrada manual segue imediata.
 * O PoC T005 permanece bloqueado até o modelo PP-OCRv5 convertido e aprovado ser provisionado.
 */
class EmbeddedRecognizer(private val context: Context) : Recognizer {
    private val manifest = "models/manifest.json"

    private fun provisioned(): Boolean = runCatching { context.assets.open(manifest).close() }.isSuccess

    override suspend fun read(image: ByteArray): RecognitionResult =
        if (!provisioned()) {
            RecognitionResult(RecognitionResult.Status.MODELO_NAO_PROVISIONADO, modelVersion = "nao-provisionado")
        } else {
            // Ponto de integração ONNX Runtime (sessão reutilizada, executor fora da UI) após aprovação do modelo.
            RecognitionResult(RecognitionResult.Status.FALHA, modelVersion = "pendente-homologacao")
        }
}
