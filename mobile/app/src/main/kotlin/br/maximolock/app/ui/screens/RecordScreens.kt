package br.maximolock.app.ui.screens

import androidx.compose.material3.TextButton
import androidx.compose.material3.AlertDialog
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material3.Checkbox
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import br.maximolock.app.data.repo.Suggestion
import br.maximolock.app.ui.Mode
import br.maximolock.app.ui.RecordState
import br.maximolock.app.ui.components.Code
import br.maximolock.app.ui.components.Notice
import br.maximolock.app.ui.components.Page
import br.maximolock.app.ui.components.PrimaryButton
import br.maximolock.app.ui.components.SecondaryButton
import br.maximolock.app.ui.components.StateCard
import br.maximolock.app.ui.components.StatusLabel
import br.maximolock.app.ui.components.Tone
import br.maximolock.app.ui.theme.Tokens
import br.maximolock.domain.CardType
import br.maximolock.domain.FieldRef
import java.time.format.DateTimeFormatter

private val fmt: DateTimeFormatter = DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm")

/** M03 — Tipo de cartão; modelos MECÂNICO e FORCE ainda em protótipo. */
@Composable
fun ChooseTypeScreen(onChoose: (CardType) -> Unit, onBack: () -> Unit) {
    Page("Tipo de cartão", onBack = onBack) {
        CardType.entries.forEach { type ->
            StateCard(if (type == CardType.FORCE) Tone.FORCE else Tone.LOCK) {
                Text(type.label, style = MaterialTheme.typography.titleMedium)
                if (type != CardType.ELETRICO) Text("Modelo em protótipo — confira todos os campos.")
                PrimaryButton("Selecionar ${type.label}") { onChoose(type) }
            }
        }
    }
}

/** M07 — Leitura embarcada com cancelamento; manual imediato. */
@Composable
fun ReadingScreen(state: RecordState, onStart: () -> Unit, onCancel: () -> Unit) {
    LaunchedEffect(Unit) { onStart() }
    Page("Lendo ficha") {
        LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
        Text("Leitura no próprio aparelho, sem envio da imagem.", style = MaterialTheme.typography.bodyLarge)
        SecondaryButton("Cancelar e preencher manualmente", onClick = onCancel)
        if (!state.reading) Text("Concluído.")
    }
}

@Composable
private fun FieldRow(label: String, ref: FieldRef?, required: Boolean, onEdit: () -> Unit) {
    StateCard(if (ref == null && required) Tone.FORCE else Tone.NEUTRAL) {
        Text(label + if (required) " *" else "", style = MaterialTheme.typography.labelMedium, color = Tokens.TextSecondary)
        if (ref == null) Text("Não informado") else {
            Code(ref.value)
            if (ref.provisional) StatusLabel("Provisório — pendente de validação", Tone.FORCE)
        }
        OutlinedButton(onClick = onEdit, modifier = Modifier.fillMaxWidth().heightIn(min = Tokens.TouchMin)) {
            Text(if (ref == null) "Escolher $label" else "Alterar $label")
        }
    }
}

/** M08 — Conferência humana obrigatória: nenhum valor lido é confirmado sem ação do usuário. */
@Composable
fun ReviewScreen(
    state: RecordState,
    onSerial: (String) -> Unit,
    onLacre: (String) -> Unit,
    onOs: (String) -> Unit,
    onConfirmDate: (Boolean) -> Unit,
    onPick: (String) -> Unit,
    onSave: () -> Unit,
    onBack: () -> Unit,
    onCancelar: () -> Unit,
) {
    val d = state.draft
    val opening = state.mode == Mode.OPENING
    Page(if (opening) "Conferir abertura" else "Conferir DESBLOQUEIO", onBack = onBack) {
        state.readingNote?.let { Notice(it, Tone.NEUTRAL) }
        Text(d.cardType.label, style = MaterialTheme.typography.titleMedium)
        if (opening) {
            OutlinedTextField(d.serial, onSerial, label = { Text("Número do cartão *") }, singleLine = true,
                modifier = Modifier.fillMaxWidth())
            if (d.rawSerial != null && d.rawSerial != d.serial) Text("Leitura original: ${d.rawSerial}")
            FieldRow("TAG", d.tag, true) { onPick("tag") }
            d.tag?.level?.let { Text("Nível: ${br.maximolock.app.data.repo.CatalogRepository.levelLabel(it)}") }
            FieldRow("Departamento", d.departamento, false) { onPick("departamento") }
            FieldRow("Solicitante", d.solicitante, true) { onPick("solicitante") }
            FieldRow("Operador", d.operador, false) { onPick("operador") }
            FieldRow("Eletricista", d.executor, false) { onPick("executor") }
            OutlinedTextField(d.lacre, onLacre, label = { Text("Lacre") }, singleLine = true, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(d.osNumero, onOs, label = { Text("Nº OS (referência não verificada)") }, singleLine = true,
                modifier = Modifier.fillMaxWidth())
            Text("Integração futura com Maximo: a OS não é consultada nem validada.", style = MaterialTheme.typography.bodyMedium)
        } else {
            StateCard(Tone.LOCK) { Text("Cartão"); Code("${state.unlockCard?.serial} · ${state.unlockCard?.tagCode}") }
            FieldRow("Solicitante do DESBLOQUEIO", d.solicitante, false) { onPick("solicitante") }
            FieldRow("Eletricista", d.executor, false) { onPick("executor") }
            if (d.evidenceId == null) Notice("Sem foto final: a baixa só é confirmada após foto final validada pelo servidor.", Tone.FORCE)
        }
        StateCard(if (d.dateConfirmed) Tone.NEUTRAL else Tone.FORCE) {
            Text("Data e hora *", style = MaterialTheme.typography.labelMedium)
            Code(d.occurredAt?.format(fmt) ?: "—")
            androidx.compose.foundation.layout.Row(Modifier.semantics { role = Role.Checkbox }) {
                Checkbox(d.dateConfirmed, onConfirmDate)
                Text("Confirmo data e hora", modifier = Modifier.heightIn(min = Tokens.TouchMin))
            }
        }
        state.issues.forEach { Notice(it.message, Tone.LOCK) }
        var confirmarSemFoto by rememberSaveable { mutableStateOf(false) }
        val semFoto = !opening && d.evidenceId == null
        PrimaryButton(if (state.saving) "Salvando…" else if (opening) "Salvar abertura"
            else if (semFoto) "Finalizar sem foto" else "Salvar DESBLOQUEIO",
            enabled = !state.saving, onClick = { if (semFoto) confirmarSemFoto = true else onSave() })
        SecondaryButton(if (opening) "Cancelar abertura" else "Cancelar desbloqueio", onClick = onCancelar)
        if (confirmarSemFoto) AlertDialog(
            onDismissRequest = { confirmarSemFoto = false },
            title = { Text("Desbloquear sem foto?") },
            text = { Text("Não há foto final e a baixa ficará pendente. Confirma o desbloqueio sem foto?") },
            confirmButton = { TextButton({ confirmarSemFoto = false; onSave() }) { Text("Sim, finalizar sem foto") } },
            dismissButton = { TextButton({ confirmarSemFoto = false }) { Text("Voltar") } })
    }
}

/** M09 — Seletor: até 3 sugestões em botões grandes com contexto; nunca autoconfirma. */
@Composable
fun PickerScreen(
    field: String,
    suggestions: List<Suggestion>,
    onQuery: (String) -> Unit,
    onChoose: (Suggestion) -> Unit,
    onPropose: (String) -> Unit,
    onBack: () -> Unit,
) {
    var q by rememberSaveable(field) { mutableStateOf("") }
    LaunchedEffect(field) { onQuery("") }
    Page("Escolher ${label(field)}", onBack = onBack) {
        OutlinedTextField(q, { q = it; onQuery(it) }, label = { Text("Buscar ${label(field)}") }, singleLine = true,
            modifier = Modifier.fillMaxWidth())
        if (suggestions.isEmpty() && q.isNotBlank()) Text("Nenhuma sugestão encontrada.")
        suggestions.forEach { s ->
            StateCard(Tone.NEUTRAL) {
                Code(s.title)
                Text(s.detail, style = MaterialTheme.typography.bodyMedium)
                SecondaryButton("Usar ${s.title}") { onChoose(s) }
            }
        }
        if (q.isNotBlank()) SecondaryButton("Não encontrei: propor “${q.trim()}”") { onPropose(q) }
    }
}

/** M10 — Cadastro provisório: segue no fluxo sem virar oficial (RF03). */
@Composable
fun ProvisionalScreen(field: String, query: String, onSubmit: (String, String?) -> Unit, onBack: () -> Unit) {
    var value by rememberSaveable { mutableStateOf(query.trim()) }
    var matricula by rememberSaveable { mutableStateOf("") }
    val person = field != "tag" && field != "departamento"
    val validMat = matricula.isEmpty() || br.maximolock.domain.Matricula.normalize(matricula) != null
    Page("Proposta provisória", onBack = onBack) {
        Notice("O valor será usado neste registro como provisório e enviado para validação do administrador.", Tone.FORCE)
        OutlinedTextField(value, { value = it }, label = { Text(label(field)) }, singleLine = true, modifier = Modifier.fillMaxWidth())
        if (field == "tag") Text("Nível sintático: ${br.maximolock.app.data.repo.CatalogRepository
            .levelLabel(br.maximolock.domain.TagRules.classify(value).level?.name)}")
        if (person) {
            OutlinedTextField(matricula, { matricula = it }, label = { Text("Matrícula (4 dígitos, opcional)") },
                singleLine = true, isError = !validMat, modifier = Modifier.fillMaxWidth())
        }
        PrimaryButton("Usar como provisório", enabled = value.isNotBlank() && validMat) {
            onSubmit(value, matricula.ifBlank { null })
        }
    }
}

/** M11/M14 — Confirmação local: salvo no aparelho, envio pendente até ACK do servidor. */
@Composable
fun SavedScreen(unlock: Boolean, onHome: () -> Unit, onDetail: () -> Unit) {
    Page(if (unlock) "DESBLOQUEIO salvo" else "Abertura salva") {
        StateCard(Tone.FORCE) {
            StatusLabel("Salvo no aparelho — envio pendente", Tone.FORCE)
            Text("O registro será enviado automaticamente quando houver rede interna.")
        }
        PrimaryButton("Ver cartão", onClick = onDetail)
        SecondaryButton("Voltar ao início", onClick = onHome)
    }
}

private fun label(field: String) = when (field) {
    "tag" -> "TAG"
    "departamento" -> "departamento"
    "solicitante" -> "solicitante"
    "operador" -> "operador"
    else -> "eletricista"
}
