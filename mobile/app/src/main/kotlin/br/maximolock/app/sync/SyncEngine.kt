package br.maximolock.app.sync

import androidx.room.withTransaction
import br.maximolock.app.data.api.ApiClient
import br.maximolock.app.data.api.ApiException
import br.maximolock.app.data.db.AppDatabase
import br.maximolock.app.data.db.CardEntity
import br.maximolock.app.data.db.EvidenceState
import br.maximolock.app.data.db.OutboxEntity
import br.maximolock.app.data.db.OutboxState
import br.maximolock.app.data.db.SyncState
import br.maximolock.app.data.repo.CatalogRepository
import br.maximolock.app.data.repo.SessionStore
import br.maximolock.app.data.vault.EvidenceVault
import org.json.JSONArray
import org.json.JSONObject

enum class SyncOutcome { DONE, RETRY, NEEDS_LOGIN }

/**
 * Drena a outbox em ordem, envia fotos com ACK próprio e baixa deltas (docs/sync.md). Nunca descarta
 * pendências; conflito e rejeição ficam visíveis para ação humana; ACK gravado em transação local.
 */
class SyncEngine(
    private val db: AppDatabase,
    private val api: ApiClient,
    private val session: SessionStore,
    private val catalog: CatalogRepository,
    private val vault: EvidenceVault,
) {
    private val outbox = db.outbox()
    private val cards = db.cards()

    suspend fun run(): SyncOutcome = try {
        if (session.token() == null) SyncOutcome.NEEDS_LOGIN else {
            pushProposals()
            pushEvents()
            pushEvidence()
            pullCatalog()
            pullChanges()
            SyncOutcome.DONE
        }
    } catch (e: ApiException.Unauthorized) {
        session.invalidateToken()
        SyncOutcome.NEEDS_LOGIN
    } catch (e: ApiException.Transient) {
        SyncOutcome.RETRY
    }

    private suspend fun pushProposals() {
        for (p in db.catalog().unsyncedProposals()) {
            val body = JSONObject().put("id", p.id).put("siteId", p.siteId).put("kind", p.kind).put("value", p.value)
                .put("details", JSONObject(p.detailsJson))
            api.proposal(body)
            db.catalog().markProposalSynced(p.id)
        }
    }

    private fun envelope(o: OutboxEntity): JSONObject = JSONObject().put("eventId", o.eventId).put("cardId", o.cardId)
        .put("baseVersion", o.baseVersion).put("type", o.type).put("occurredAt", o.occurredAt)
        .put("recordedAt", o.recordedAt).put("grantId", o.grantId).put("payload", JSONObject(o.payloadJson))

    private suspend fun pushEvents() {
        while (true) {
            val batch = outbox.pending(50)
            if (batch.isEmpty()) return
            val results = api.postEvents(JSONArray(batch.map { envelope(it) }))
            var progressed = false
            for (i in 0 until results.length()) {
                val r = results.getJSONObject(i)
                progressed = apply(r) || progressed
            }
            if (!progressed) return
        }
    }

    /** Retorna true quando o evento saiu do estado PENDENTE. */
    private suspend fun apply(r: JSONObject): Boolean {
        val eventId = r.getString("eventId")
        val cardId = r.getString("cardId")
        val code = if (r.isNull("errorCode")) null else r.getString("errorCode")
        val now = System.currentTimeMillis()
        return db.withTransaction {
            when (r.getString("result")) {
                "accepted", "duplicate" -> {
                    outbox.setState(eventId, OutboxState.ACK, null)
                    val open = outbox.openForCard(cardId)
                    cards.ackCard(cardId, r.getInt("serverVersion"),
                        if (open == 0) SyncState.CONFIRMADO else SyncState.LOCAL_PENDENTE, now)
                    true
                }
                "conflict" -> { outbox.setState(eventId, OutboxState.CONFLITO, code); cards.setSyncState(cardId, SyncState.CONFLITO, now); true }
                "quarantined" -> { outbox.setState(eventId, OutboxState.QUARENTENA, code); cards.setSyncState(cardId, SyncState.QUARENTENA, now); true }
                else -> if (code == "CARTAO_NAO_ENCONTRADO") false else {
                    outbox.setState(eventId, OutboxState.REJEITADO, code); cards.setSyncState(cardId, SyncState.ERRO, now); true
                }
            }
        }
    }

    private suspend fun pushEvidence() {
        for (ev in cards.evidencesToUpload()) {
            val card = cards.card(ev.cardId ?: continue) ?: continue
            if (card.serverVersion == 0) continue // abertura ainda sem ACK central
            try {
                val res = api.uploadEvidence(ev.id, card.id, ev.phase, ev.sha256, vault.get(ev.id))
                cards.setEvidenceState(ev.id, EvidenceState.VALIDADA_SERVIDOR)
                if (res.optBoolean("baixaConfirmada")) cards.setBaixa(card.id, true)
            } catch (e: ApiException.Rejected) {
                if (e.code != 409) cards.setEvidenceState(ev.id, EvidenceState.ERRO)
            }
        }
    }

    private suspend fun pullCatalog() {
        var more = true
        while (more) more = catalog.applyDelta(api.catalogs(session.cursor("catalog")))
    }

    private suspend fun pullChanges() {
        var more = true
        while (more) {
            val page = api.changes(session.cursor("cards"))
            val items = page.getJSONArray("items")
            db.withTransaction {
                for (i in 0 until items.length()) merge(items.getJSONObject(i))
                session.setCursor("cards", page.getLong("nextCursor"))
            }
            more = page.optBoolean("hasMore")
        }
    }

    /** Estado central aceito; não sobrescreve cartão com evento local ainda pendente. */
    private suspend fun merge(c: JSONObject) {
        val id = c.getString("id")
        val local = cards.card(id)
        val confirmed = c.getBoolean("baixaConfirmada")
        if (local != null && outbox.openForCard(id) > 0) {
            if (confirmed) cards.setBaixa(id, true)
            return
        }
        cards.upsertCard(CardEntity(id, c.getString("siteId"), c.getString("type"), c.getString("serial"), c.getString("tag"),
            if (c.isNull("tagLevel")) null else c.getString("tagLevel"), c.getString("docState"), c.getInt("version"),
            c.getString("openedAt"), local?.unlockAt, local?.snapshotJson ?: "{}", SyncState.CONFIRMADO, confirmed,
            local?.origin ?: "SERVIDOR", System.currentTimeMillis()))
    }
}
