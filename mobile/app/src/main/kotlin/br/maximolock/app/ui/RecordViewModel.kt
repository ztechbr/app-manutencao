package br.maximolock.app.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import br.maximolock.app.MaximoLockApp
import br.maximolock.app.data.db.CardEntity
import br.maximolock.app.data.repo.OfflineSession
import br.maximolock.app.data.repo.RecordDraft
import br.maximolock.app.data.repo.Suggestion
import br.maximolock.app.recognition.RecognitionResult
import br.maximolock.app.sync.SyncWorker
import br.maximolock.domain.CardRules
import br.maximolock.domain.CardType
import br.maximolock.domain.FieldRef
import br.maximolock.domain.ValidationIssue
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import org.json.JSONObject
import java.time.OffsetDateTime

enum class Mode { OPENING, UNLOCK }

data class RecordState(
    val mode: Mode = Mode.OPENING,
    val draft: RecordDraft = RecordDraft(),
    val unlockCard: CardEntity? = null,
    val photoBytes: ByteArray? = null,
    val reading: Boolean = false,
    val readingNote: String? = null,
    val suggestions: Map<String, List<Suggestion>> = emptyMap(),
    val issues: List<ValidationIssue> = emptyList(),
    val saving: Boolean = false,
)

/** Fluxo Foto → Conferir → Salvar. Resultado tardio do reconhecimento nunca sobrescreve edição humana. */
class RecordViewModel(app: Application) : AndroidViewModel(app) {
    private val c = (app as MaximoLockApp).container
    private val _state = MutableStateFlow(RecordState())
    val state: StateFlow<RecordState> = _state.asStateFlow()
    private var readJob: Job? = null
    private var suggestJob: Job? = null
    private val edited = mutableSetOf<String>()

    fun startOpening(type: CardType) {
        edited.clear()
        _state.value = RecordState(mode = Mode.OPENING, draft = RecordDraft(cardType = type, occurredAt = OffsetDateTime.now()))
    }

    fun startUnlock(card: CardEntity) {
        edited.clear()
        _state.value = RecordState(mode = Mode.UNLOCK, unlockCard = card,
            draft = RecordDraft(cardType = CardType.valueOf(card.cardType), serial = card.serial, occurredAt = OffsetDateTime.now()))
    }

    /** Persiste a foto cifrada imediatamente (sobrevive a reinício). */
    fun usePhoto(bytes: ByteArray, onSaved: () -> Unit) = viewModelScope.launch {
        val phase = if (_state.value.mode == Mode.OPENING) "INICIAL" else "FINAL"
        val id = withContext(Dispatchers.IO) { c.cards.captureEvidence(bytes, phase) }
        _state.update { it.copy(photoBytes = bytes, draft = it.draft.copy(evidenceId = id)) }
        onSaved()
    }

    /** Leitura embarcada cancelável com limite de 5 s (ADR-008); manual sempre disponível. */
    fun read(onDone: () -> Unit) {
        val bytes = _state.value.photoBytes ?: return onDone()
        _state.update { it.copy(reading = true, readingNote = null) }
        readJob = viewModelScope.launch {
            val result = withTimeoutOrNull(5_000) { withContext(Dispatchers.Default) { c.recognizer.read(bytes) } }
            val note = when (result?.status) {
                null -> "Leitura excedeu o tempo limite. Preencha manualmente."
                RecognitionResult.Status.OK -> null
                RecognitionResult.Status.MODELO_NAO_PROVISIONADO -> "Modelo de leitura não provisionado neste aparelho. Preencha manualmente."
                RecognitionResult.Status.FALHA -> "Não foi possível ler a ficha. Preencha manualmente."
            }
            result?.fields?.get("serial")?.let { raw -> if ("serial" !in edited) setSerial(raw, fromOcr = true) }
            _state.update { it.copy(reading = false, readingNote = note) }
            onDone()
        }
    }

    fun cancelRead() {
        readJob?.cancel()
        _state.update { it.copy(reading = false, readingNote = "Leitura cancelada. Preencha manualmente.") }
    }

    fun setSerial(value: String, fromOcr: Boolean = false) {
        if (!fromOcr) edited += "serial"
        _state.update { it.copy(draft = it.draft.copy(serial = value, rawSerial = if (fromOcr) value else it.draft.rawSerial)) }
    }

    fun setLacre(value: String) = _state.update { it.copy(draft = it.draft.copy(lacre = value)) }
    fun setOs(value: String) = _state.update { it.copy(draft = it.draft.copy(osNumero = value)) }
    fun setDate(value: OffsetDateTime) { edited += "data"; _state.update { it.copy(draft = it.draft.copy(occurredAt = value, dateConfirmed = false)) } }
    fun confirmDate(confirmed: Boolean) = _state.update { it.copy(draft = it.draft.copy(dateConfirmed = confirmed)) }

    fun suggest(field: String, query: String, session: OfflineSession) {
        // Só a última digitação é buscada: o catálogo real tem milhares de TAGs.
        suggestJob?.cancel()
        suggestJob = viewModelScope.launch {
            if (query.isNotEmpty()) delay(250)
            val list = withContext(Dispatchers.Default) {
                when (field) {
                    "tag" -> c.catalog.tagSuggestions(session.siteId, query, if (query.isBlank()) 0 else 8)
                    "departamento" -> c.catalog.departmentSuggestions(session.siteId, query)
                    else -> c.catalog.peopleSuggestions(session.siteId, query, 8)
                }
            }
            _state.update { it.copy(suggestions = it.suggestions + (field to list)) }
        }
    }

    /** Escolha explícita do usuário (um toque); homônimos exibem matrícula e departamento. */
    fun choose(field: String, s: Suggestion) {
        edited += field
        val ref = FieldRef(value = s.title, entityId = if (s.provisional) null else s.id,
            proposalId = if (s.provisional) s.id else null, origin = "SUGESTAO", level = s.level)
        _state.update { st -> st.copy(draft = st.draft.withField(field, ref)) }
    }

    fun propose(field: String, value: String, matricula: String?, session: OfflineSession, onDone: () -> Unit) =
        viewModelScope.launch {
            val kind = when (field) { "tag" -> "TAG"; "departamento" -> "DEPARTAMENTO"; else -> "PESSOA" }
            val details = JSONObject().apply { matricula?.let { put("matricula", it) } }
            val s = withContext(Dispatchers.IO) { c.catalog.propose(session.siteId, kind, value, details) }
            choose(field, s)
            onDone()
        }

    fun save(session: OfflineSession, onSaved: (String) -> Unit) {
        val st = _state.value
        val d = st.draft
        val issues = if (st.mode == Mode.OPENING) CardRules.validateOpening(d.serial, d.tag, d.solicitante, d.dateConfirmed)
        else CardRules.validateUnlock(java.time.OffsetDateTime.parse(st.unlockCard!!.openedAt), d.occurredAt!!, d.dateConfirmed)
        _state.update { it.copy(issues = issues) }
        if (issues.isNotEmpty()) return
        _state.update { it.copy(saving = true) }
        viewModelScope.launch {
            val id = withContext(Dispatchers.IO) {
                if (st.mode == Mode.OPENING) c.cards.saveOpening(d, session)
                else st.unlockCard!!.id.also { c.cards.saveUnlock(st.unlockCard, d, session) }
            }
            SyncWorker.request(getApplication())
            _state.update { it.copy(saving = false) }
            onSaved(id)
        }
    }
}

private fun RecordDraft.withField(field: String, ref: FieldRef): RecordDraft = when (field) {
    "tag" -> copy(tag = ref)
    "departamento" -> copy(departamento = ref)
    "solicitante" -> copy(solicitante = ref)
    "operador" -> copy(operador = ref)
    else -> copy(executor = ref)
}
