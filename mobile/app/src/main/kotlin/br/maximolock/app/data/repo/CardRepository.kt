package br.maximolock.app.data.repo

import androidx.room.withTransaction
import br.maximolock.app.data.db.AppDatabase
import br.maximolock.app.data.db.CardEntity
import br.maximolock.app.data.db.EvidenceEntity
import br.maximolock.app.data.db.EvidenceState
import br.maximolock.app.data.db.OutboxEntity
import br.maximolock.app.data.db.OutboxState
import br.maximolock.app.data.db.SyncState
import br.maximolock.app.data.vault.EvidenceVault
import br.maximolock.domain.CanonicalJson
import br.maximolock.domain.CardType
import br.maximolock.domain.DocState
import br.maximolock.domain.FieldRef
import org.json.JSONObject
import java.time.OffsetDateTime
import java.time.temporal.ChronoUnit
import java.util.UUID

/** Rascunho editável; sobrevive à recriação da Activity via ViewModel e foto já persistida no cofre. */
data class RecordDraft(
    val cardType: CardType = CardType.ELETRICO,
    val serial: String = "",
    val tag: FieldRef? = null,
    val departamento: FieldRef? = null,
    val solicitante: FieldRef? = null,
    val operador: FieldRef? = null,
    val executor: FieldRef? = null,
    val occurredAt: OffsetDateTime? = null,
    val dateConfirmed: Boolean = false,
    val lacre: String = "",
    val osNumero: String = "",
    val evidenceId: String? = null,
    val rawSerial: String? = null,
)

class CardRepository(private val db: AppDatabase, private val vault: EvidenceVault) {
    private val cards = db.cards()
    private val outbox = db.outbox()

    fun observeCards() = cards.observeCards()
    fun observeCard(id: String) = cards.observeCard(id)
    fun observeOutbox() = outbox.observeAll()
    fun observePendingCount() = outbox.observePendingCount()
    fun observePendingPhotos() = outbox.observePendingPhotos()
    suspend fun card(id: String) = cards.card(id)
    suspend fun search(q: String) = cards.search(q.trim(), q.trim().uppercase())
    suspend fun openCards() = cards.openCards()
    suspend fun evidences(cardId: String) = cards.evidences(cardId)
    fun photo(id: String): ByteArray = vault.get(id)

    /** A foto é persistida (cifrada) antes de qualquer edição, para não se perder em reinício. */
    suspend fun captureEvidence(bytes: ByteArray, phase: String): String {
        val id = UUID.randomUUID().toString()
        val stored = vault.put(id, bytes)
        cards.upsertEvidence(EvidenceEntity(id, null, phase, stored.sha256, stored.size, EvidenceState.LOCAL, now()))
        return id
    }

    /** Foto final enviada depois do desbloqueio: sobe sozinha e o servidor confirma a baixa (ADR-034). */
    suspend fun addFinalPhoto(cardId: String, bytes: ByteArray) {
        linkEvidence(captureEvidence(bytes, "FINAL"), cardId, "FINAL")
    }

    private fun now() = System.currentTimeMillis()
    private fun recordedAt() = OffsetDateTime.now().truncatedTo(ChronoUnit.SECONDS).toString()

    private fun openingPayload(d: RecordDraft, siteId: String): Map<String, Any?> = mapOf(
        "serial" to d.serial.trim(), "cardType" to d.cardType.name, "siteId" to siteId,
        "model" to if (d.cardType == CardType.ELETRICO) "ELETRICO-v1" else "${d.cardType.name}-prototipo",
        "dateConfirmed" to d.dateConfirmed, "tag" to d.tag?.toPayload(), "departamento" to d.departamento?.toPayload(),
        "solicitante" to d.solicitante?.toPayload(), "operador" to d.operador?.toPayload(),
        "executor" to d.executor?.toPayload(), "lacre" to d.lacre.trim().ifEmpty { null },
        "os" to if (d.osNumero.isBlank()) mapOf("mode" to "NAO_INTEGRADA", "numero" to null)
        else mapOf("mode" to "REFERENCIA_NAO_VERIFICADA", "numero" to d.osNumero.trim()),
        "evidenceIds" to listOfNotNull(d.evidenceId),
    )

    /** Uma transação Room: cartão, vínculo da evidência e evento na outbox (ADR-016). */
    suspend fun saveOpening(d: RecordDraft, session: OfflineSession): String {
        val cardId = UUID.randomUUID().toString()
        val occurred = requireNotNull(d.occurredAt).truncatedTo(ChronoUnit.SECONDS).toString()
        val payload = openingPayload(d, session.siteId)
        db.withTransaction {
            cards.insertCard(CardEntity(cardId, session.siteId, d.cardType.name, d.serial.trim(), d.tag!!.value,
                d.tag.level, DocState.ABERTURA_REGISTRADA.name, 0, occurred, null, JSONObject(payload).toString(),
                SyncState.LOCAL_PENDENTE, false, "LOCAL", now()))
            d.evidenceId?.let { linkEvidence(it, cardId, "INICIAL") }
            enqueue(cardId, "OPENING_RECORDED", 0, occurred, payload, session)
        }
        return cardId
    }

    suspend fun saveUnlock(card: CardEntity, d: RecordDraft, session: OfflineSession) {
        val occurred = requireNotNull(d.occurredAt).truncatedTo(ChronoUnit.SECONDS).toString()
        val payload = mapOf("dateConfirmed" to d.dateConfirmed, "solicitante" to d.solicitante?.toPayload(),
            "executor" to d.executor?.toPayload(), "evidenceIds" to listOfNotNull(d.evidenceId))
        val base = if (card.serverVersion == 0) 1 else card.serverVersion
        db.withTransaction {
            cards.upsertCard(card.copy(docState = DocState.DESBLOQUEIO_REGISTRADO.name, unlockAt = occurred,
                syncState = SyncState.LOCAL_PENDENTE, updatedAtMillis = now()))
            d.evidenceId?.let { linkEvidence(it, card.id, "FINAL") }
            enqueue(card.id, "UNLOCK_RECORDED", base, occurred, payload, session)
        }
    }

    private suspend fun linkEvidence(id: String, cardId: String, phase: String) {
        val stored = requireNotNull(cards.evidence(id)) { "evidência ausente" }
        cards.upsertEvidence(stored.copy(cardId = cardId, phase = phase))
    }

    private suspend fun enqueue(cardId: String, type: String, base: Int, occurred: String, payload: Map<String, Any?>,
                                session: OfflineSession) {
        val hash = CanonicalJson.contentHash(cardId, base, type, occurred, payload)
        outbox.insertOutbox(OutboxEntity(UUID.randomUUID().toString(), cardId, outbox.maxSeq() + 1, type, base, occurred,
            recordedAt(), CanonicalJson.encode(payload), hash, session.grantId, OutboxState.PENDENTE, 0, null))
    }
}
