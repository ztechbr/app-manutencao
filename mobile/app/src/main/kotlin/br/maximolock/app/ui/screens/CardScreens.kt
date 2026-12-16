package br.maximolock.app.ui.screens

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import br.maximolock.app.data.db.CardEntity
import br.maximolock.app.data.db.OutboxEntity
import br.maximolock.app.data.db.SyncState
import br.maximolock.app.ui.components.Code
import br.maximolock.app.ui.components.Notice
import br.maximolock.app.ui.components.Page
import br.maximolock.app.ui.components.PrimaryButton
import br.maximolock.app.ui.components.SecondaryButton
import br.maximolock.app.ui.components.StateCard
import br.maximolock.app.ui.components.StatusLabel
import br.maximolock.app.ui.components.Tone

private val local: java.time.format.DateTimeFormatter = java.time.format.DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm")

/** Instante ISO exibido no fuso do aparelho; valor bruto se não for interpretável. */
fun localTime(iso: String?): String = iso?.let {
    runCatching { java.time.OffsetDateTime.parse(it).atZoneSameInstant(java.time.ZoneId.systemDefault()).format(local) }
        .getOrDefault(it)
} ?: "—"

/** Texto de situação; nunca "liberado" nem "sem risco". */
fun statusOf(c: CardEntity): Pair<String, Tone> = when {
    c.docState == "DESBLOQUEIO_REGISTRADO" && c.baixaConfirmada -> "Desbloqueio confirmado" to Tone.CONFIRMED
    c.docState == "DESBLOQUEIO_REGISTRADO" -> "Desbloqueio registrado — baixa pendente" to Tone.FORCE
    c.cardType == "FORCE" -> "FORCE ativo" to Tone.FORCE
    else -> "Bloqueio ativo" to Tone.LOCK
}

fun syncText(state: String): Pair<String, Tone> = when (state) {
    SyncState.CONFIRMADO -> "Confirmado pelo servidor" to Tone.NEUTRAL
    SyncState.CONFLITO -> "Conflito — ação do administrador" to Tone.LOCK
    SyncState.QUARENTENA -> "Em quarentena — revisão necessária" to Tone.LOCK
    SyncState.ERRO -> "Rejeitado — verifique" to Tone.LOCK
    else -> "Salvo no aparelho — envio pendente" to Tone.FORCE
}

@Composable
private fun CardItem(c: CardEntity, action: String, onClick: () -> Unit) {
    val (status, tone) = statusOf(c)
    StateCard(tone) {
        Code("${c.serial} · ${c.tagCode}")
        StatusLabel(status, tone)
        Text(syncText(c.syncState).first, style = MaterialTheme.typography.bodyMedium)
        SecondaryButton(action, onClick = onClick)
    }
}

/** M12 — Meus cartões (projeção local). */
@Composable
fun CardsScreen(cards: List<CardEntity>, onOpen: (String) -> Unit, onBack: () -> Unit) {
    Page("Meus cartões", onBack = onBack) {
        if (cards.isEmpty()) Text("Nenhum cartão neste aparelho.")
        cards.forEach { c -> CardItem(c, "Ver detalhes") { onOpen(c.id) } }
    }
}

/** M13 — Localizar cartão para DESBLOQUEIO por número ou TAG. */
@Composable
fun LocateScreen(results: List<CardEntity>, onSearch: (String) -> Unit, onChoose: (CardEntity) -> Unit, onBack: () -> Unit) {
    var q by rememberSaveable { mutableStateOf("") }
    Page("Localizar cartão", onBack = onBack) {
        OutlinedTextField(q, { q = it; onSearch(it) }, label = { Text("Número do cartão ou TAG") }, singleLine = true,
            modifier = Modifier.fillMaxWidth())
        LaunchedEffect(Unit) { onSearch(q) }
        val open = results.filter { it.docState == "ABERTURA_REGISTRADA" }
        if (open.isEmpty()) Notice(if (q.isBlank()) "Nenhum cartão aguardando desbloqueio neste aparelho."
            else "Nenhum cartão aberto encontrado neste aparelho.", Tone.NEUTRAL)
        if (q.isBlank() && open.isNotEmpty()) Text("Cartões aguardando desbloqueio:")
        if (q.isNotBlank() && open.size > 1) Text("Mais de um cartão para a mesma TAG: confira o número.")
        open.forEach { c -> CardItem(c, "Registrar DESBLOQUEIO deste cartão") { onChoose(c) } }
    }
}

/** M15 — Detalhe com estados documental, de entrega e baixa separados. */
@Composable
fun DetailScreen(card: CardEntity?, photos: Int, finalPhotoSaved: Boolean, onUnlock: () -> Unit, onFinalPhoto: () -> Unit,
                 onConflict: () -> Unit, canRecord: Boolean, onBack: () -> Unit) {
    Page("Detalhe do cartão", onBack = onBack) {
        if (card == null) { Text("Cartão não encontrado."); return@Page }
        val (status, tone) = statusOf(card)
        StateCard(tone) {
            Code("${card.serial} · ${card.tagCode}")
            StatusLabel(status, tone)
            Text("Abertura: ${localTime(card.openedAt)}")
            card.unlockAt?.let { Text("DESBLOQUEIO: ${localTime(it)}") }
            Text("Fotos neste aparelho: $photos")
        }
        val (sync, syncTone) = syncText(card.syncState)
        StateCard(syncTone) { Text("Entrega", style = MaterialTheme.typography.labelMedium); Text(sync) }
        if (card.syncState == SyncState.CONFLITO) SecondaryButton("Ver conflito", onClick = onConflict)
        if (card.docState == "ABERTURA_REGISTRADA" && canRecord) PrimaryButton("Registrar DESBLOQUEIO", onClick = onUnlock)
        if (card.docState == "DESBLOQUEIO_REGISTRADO" && !card.baixaConfirmada) {
            if (finalPhotoSaved) Notice("Foto final salva, aguardando envio.", Tone.FORCE)
            else if (canRecord) PrimaryButton("Tirar foto final", onClick = onFinalPhoto)
        }
        Text("OS: Integração futura", style = MaterialTheme.typography.bodyMedium)
    }
}

/** M16 — Pendências: nenhuma é descartada silenciosamente. */
@Composable
fun PendingScreen(items: List<OutboxEntity>, onSync: () -> Unit, onOpen: (String) -> Unit, onBack: () -> Unit) {
    Page("Pendências", onBack = onBack) {
        SecondaryButton("Tentar sincronizar agora", onClick = onSync)
        val open = items.filter { it.state != "ACK" }
        if (open.isEmpty()) Text("Nenhuma pendência.")
        open.forEach { o ->
            val tone = if (o.state == "PENDENTE") Tone.FORCE else Tone.LOCK
            StateCard(tone) {
                Text(if (o.type == "OPENING_RECORDED") "Abertura" else if (o.type == "UNLOCK_RECORDED") "DESBLOQUEIO" else "Correção",
                    style = MaterialTheme.typography.titleMedium)
                StatusLabel(o.state, tone)
                o.lastError?.let { Text("Motivo: $it") }
                Text("Tentativas: ${o.attempts}")
                SecondaryButton("Abrir cartão") { onOpen(o.cardId) }
            }
        }
    }
}

/** M17 — Conflito: o aparelho não decide; a versão local fica preservada para o administrador. */
@Composable
fun ConflictScreen(card: CardEntity?, onBack: () -> Unit) {
    Page("Conflito", onBack = onBack) {
        Notice("Outro registro alterou este cartão. Sua versão foi preservada e aguarda decisão do administrador.", Tone.LOCK)
        card?.let { Code("${it.serial} · ${it.tagCode}") }
        Text("Não registre novamente: isso criaria duplicidade.", style = MaterialTheme.typography.bodyLarge)
    }
}
