package br.maximolock.app.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.foundation.text.KeyboardOptions
import br.maximolock.app.data.repo.OfflineSession
import br.maximolock.app.ui.LoginState
import br.maximolock.app.ui.ServerState
import br.maximolock.app.ui.ServerUnlockState
import br.maximolock.app.ui.components.Notice
import br.maximolock.app.ui.components.Page
import br.maximolock.app.ui.components.PrimaryButton
import br.maximolock.app.ui.components.SecondaryButton
import br.maximolock.app.ui.components.StateCard
import br.maximolock.app.ui.components.Tone
import java.time.format.DateTimeFormatter

private val hhmm: DateTimeFormatter = DateTimeFormatter.ofPattern("dd/MM HH:mm")

/** M01 — Login online com dispositivo provisionado. A senha nunca é persistida. */
@Composable
fun LoginScreen(state: LoginState, server: String, onServer: () -> Unit, onSubmit: (String, String, String) -> Unit) {
    var user by rememberSaveable { mutableStateOf("") }
    var password by rememberSaveable { mutableStateOf("") }
    var device by rememberSaveable(state.deviceId) { mutableStateOf(state.deviceId) }
    Page("Maximo Lock") {
        Text("Entrar", style = MaterialTheme.typography.headlineMedium)
        OutlinedTextField(user, { user = it }, label = { Text("Usuário") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(password, { password = it }, label = { Text("Senha") }, singleLine = true,
            visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth())
        OutlinedTextField(device, { device = it }, label = { Text("Identificador do dispositivo (TI)") }, singleLine = true,
            modifier = Modifier.fillMaxWidth())
        state.error?.let { Notice(it, Tone.LOCK) }
        PrimaryButton(if (state.busy) "Entrando…" else "Entrar", enabled = !state.busy && user.isNotBlank() && password.isNotBlank()
            && device.isNotBlank()) { onSubmit(user, password, device) }
        Text("O primeiro acesso exige a rede interna. Depois, o registro funciona offline por até 12 horas.",
            style = MaterialTheme.typography.bodyMedium)
        Text("Servidor: $server", style = MaterialTheme.typography.bodyMedium)
        SecondaryButton("Configurar servidor", onClick = onServer)
    }
}

/** Desbloqueio da configuração do servidor (ADR-010): senha da TI, nunca persistida. */
@Composable
fun ServerUnlockScreen(state: ServerUnlockState, onSubmit: (String) -> Unit, onBack: () -> Unit) {
    var password by remember { mutableStateOf("") }
    Page("Configuração do servidor", onBack = onBack) {
        Text("Área restrita à TI. Informe a senha de configuração.", style = MaterialTheme.typography.bodyMedium)
        OutlinedTextField(password, { password = it }, label = { Text("Senha da TI") }, singleLine = true,
            visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth())
        state.error?.let { Notice(it, Tone.LOCK) }
        PrimaryButton("Desbloquear", enabled = password.isNotEmpty()) {
            onSubmit(password)
            password = ""
        }
    }
}

/** Servidor remoto (ADR-008): só HTTPS; testa a conexão; trocar apaga dados locais já confirmados. */
@Composable
fun ServerScreen(state: ServerState, buildDefault: String, onSave: (String) -> Unit, onDefault: () -> Unit, onBack: () -> Unit) {
    var url by rememberSaveable(state.current) { mutableStateOf(state.current) }
    Page("Servidor", onBack = onBack) {
        Text("Atual: ${state.current}" + if (state.custom) "" else " (padrão do aplicativo)",
            style = MaterialTheme.typography.bodyMedium)
        OutlinedTextField(url, { url = it }, label = { Text("Endereço do servidor (https://…)") }, singleLine = true,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri), modifier = Modifier.fillMaxWidth())
        state.error?.let { Notice(it, Tone.LOCK) }
        PrimaryButton(if (state.busy) "Testando conexão…" else "Testar e salvar", enabled = !state.busy && url.isNotBlank()) {
            onSave(url)
        }
        if (state.custom) SecondaryButton("Voltar ao padrão ($buildDefault)", onClick = onDefault)
        Notice("Trocar de servidor só é permitido sem pendências de envio e apaga deste aparelho os dados do " +
            "servidor anterior. Em aparelhos gerenciados, o endereço é definido pela TI.", Tone.NEUTRAL)
    }
}

/** M18 — Sessão offline vencida: bloqueia novos registros; fila, fotos e rascunhos permanecem. */
@Composable
fun SessionExpiredScreen(pending: Int, onLogin: () -> Unit) {
    Page("Sessão expirada") {
        Notice("A autorização offline venceu. Novos registros ficam bloqueados até um novo login online.", Tone.FORCE)
        Text("$pending evento(s) aguardando envio permanecem guardados neste aparelho.", style = MaterialTheme.typography.bodyLarge)
        PrimaryButton("Entrar novamente", onClick = onLogin)
    }
}

/** M02 — Início: ações principais e estado da fila sempre visível. */
@Composable
fun HomeScreen(
    session: OfflineSession,
    pendingEvents: Int,
    pendingPhotos: Int,
    onOpen: () -> Unit,
    onUnlock: () -> Unit,
    onCards: () -> Unit,
    onPending: () -> Unit,
    onSync: () -> Unit,
    onLogout: () -> Unit,
) {
    Page("Maximo Lock") {
        Text("Olá, ${session.name}", style = MaterialTheme.typography.titleLarge)
        Text("Perfil ${session.role} · autorização offline até ${session.grantExpiresAt.format(hhmm)}",
            style = MaterialTheme.typography.bodyMedium)
        if (!session.canRecord) Notice("Perfil de consulta: registro desabilitado neste aparelho.", Tone.NEUTRAL)
        PrimaryButton("Registrar abertura", enabled = session.canRecord, onClick = onOpen)
        PrimaryButton("Registrar DESBLOQUEIO", enabled = session.canRecord, onClick = onUnlock)
        SecondaryButton("Meus cartões", onClick = onCards)
        StateCard(if (pendingEvents + pendingPhotos == 0) Tone.NEUTRAL else Tone.FORCE) {
            Text("Sincronização", style = MaterialTheme.typography.titleMedium)
            Text(if (pendingEvents + pendingPhotos == 0) "Nada pendente neste aparelho."
            else "$pendingEvents registro(s) e $pendingPhotos foto(s) aguardando envio.")
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            androidx.compose.foundation.layout.Box(Modifier.weight(1f)) { SecondaryButton("Pendências", onClick = onPending) }
            androidx.compose.foundation.layout.Box(Modifier.weight(1f)) { SecondaryButton("Sincronizar", onClick = onSync) }
        }
        SecondaryButton("Sair", onClick = onLogout)
    }
}

