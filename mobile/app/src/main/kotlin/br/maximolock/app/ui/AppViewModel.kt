package br.maximolock.app.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import br.maximolock.app.BuildConfig
import br.maximolock.app.MaximoLockApp
import br.maximolock.app.data.api.ApiException
import br.maximolock.app.data.db.CardEntity
import br.maximolock.app.data.db.OutboxEntity
import br.maximolock.app.data.repo.OfflineSession
import br.maximolock.app.sync.SyncWorker
import br.maximolock.domain.AdminPassword
import br.maximolock.domain.ServerUrl
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.OffsetDateTime

sealed interface Route {
    data object Login : Route
    data object SessionExpired : Route
    data object Home : Route
    data object ChooseType : Route
    data object Camera : Route
    data object ImageReview : Route
    data object Reading : Route
    data object Review : Route
    data class Picker(val field: String) : Route
    data class Provisional(val field: String, val query: String) : Route
    data class OpeningDone(val cardId: String) : Route
    data object Cards : Route
    data object Locate : Route
    data class Detail(val cardId: String) : Route
    data class UnlockDone(val cardId: String) : Route
    data object Pending : Route
    data class FinalCamera(val cardId: String) : Route
    data class FinalReview(val cardId: String) : Route
    data class Conflict(val cardId: String) : Route
    data object ServerUnlock : Route
    data object Server : Route
}

data class LoginState(val busy: Boolean = false, val error: String? = null, val deviceId: String = "")

data class ServerUnlockState(val error: String? = null)

data class ServerState(val current: String = "", val custom: Boolean = false, val busy: Boolean = false,
                       val error: String? = null)

/** Sessão, navegação e projeções persistidas (Room é a fonte de leitura da UI). */
class AppViewModel(app: Application) : AndroidViewModel(app) {
    val container = (app as MaximoLockApp).container
    private val stack = ArrayDeque<Route>()
    private val _route = MutableStateFlow<Route>(Route.Login)
    val route: StateFlow<Route> = _route.asStateFlow()
    private val _session = MutableStateFlow<OfflineSession?>(null)
    val session: StateFlow<OfflineSession?> = _session.asStateFlow()
    private val _login = MutableStateFlow(LoginState())
    val login: StateFlow<LoginState> = _login.asStateFlow()
    private val _server = MutableStateFlow(ServerState())
    val server: StateFlow<ServerState> = _server.asStateFlow()
    private val _serverUnlock = MutableStateFlow(ServerUnlockState())
    val serverUnlock: StateFlow<ServerUnlockState> = _serverUnlock.asStateFlow()

    val cards: StateFlow<List<CardEntity>> = container.cards.observeCards()
        .stateIn(viewModelScope, SharingStarted.Eagerly, emptyList())
    val outbox: StateFlow<List<OutboxEntity>> = container.cards.observeOutbox()
        .stateIn(viewModelScope, SharingStarted.Eagerly, emptyList())
    val pendingEvents: StateFlow<Int> = container.cards.observePendingCount()
        .stateIn(viewModelScope, SharingStarted.Eagerly, 0)
    val pendingPhotos: StateFlow<Int> = container.cards.observePendingPhotos()
        .stateIn(viewModelScope, SharingStarted.Eagerly, 0)

    init {
        viewModelScope.launch {
            val current = container.session.current()
            _login.value = LoginState(deviceId = container.session.lastDeviceId() ?: "")
            _session.value = current
            _route.value = when {
                current == null -> Route.Login
                !current.isValid(OffsetDateTime.now()) -> Route.SessionExpired
                else -> Route.Home
            }
        }
    }

    fun go(route: Route) {
        stack.addLast(_route.value)
        _route.value = route
    }

    /** Troca a tela atual sem empilhar: telas transitórias não entram no caminho do "Voltar". */
    fun replace(route: Route) {
        _route.value = route
    }

    fun back() {
        _route.value = stack.removeLastOrNull() ?: Route.Home
    }

    fun home() {
        stack.clear()
        _route.value = Route.Home
    }

    /** Concessão offline vencida bloqueia novos registros, sem apagar rascunhos, fotos ou fila (AT72). */
    fun guardSession(): Boolean {
        val s = _session.value
        if (s == null || !s.isValid(OffsetDateTime.now())) {
            stack.clear()
            _route.value = Route.SessionExpired
            return false
        }
        return true
    }

    fun signIn(user: String, password: String, deviceId: String) {
        _login.value = _login.value.copy(busy = true, error = null)
        viewModelScope.launch {
            val message = try {
                val result = withContext(Dispatchers.IO) {
                    container.api.login(user.trim(), password, deviceId.trim(), BuildConfig.VERSION_NAME)
                }
                container.session.save(result, deviceId.trim())
                _session.value = container.session.current()
                SyncWorker.request(getApplication())
                null
            } catch (e: ApiException.Unauthorized) {
                "Usuário ou senha inválidos."
            } catch (e: ApiException.Forbidden) {
                "Dispositivo não provisionado para este usuário. Procure a TI."
            } catch (e: ApiException) {
                "Servidor indisponível. O primeiro acesso exige a intranet."
            }
            _login.value = _login.value.copy(busy = false, error = message, deviceId = deviceId)
            if (message == null) home()
        }
    }

    fun signOut() = viewModelScope.launch {
        container.session.logout()
        _session.value = null
        stack.clear()
        _route.value = Route.Login
    }

    fun syncNow() = SyncWorker.request(getApplication())

    fun serverAddress(): String = container.server.baseUrl()

    /** A tela "Servidor" só abre após a senha da TI (ADR-026). */
    fun openServer() {
        _serverUnlock.value = ServerUnlockState()
        go(Route.ServerUnlock)
    }

    fun unlockServer(password: String) {
        when (val r = container.server.adminPassword.check(password)) {
            AdminPassword.Result.Ok -> {
                _serverUnlock.value = ServerUnlockState()
                _server.value = ServerState(container.server.baseUrl(), container.server.isCustom())
                _route.value = Route.Server // substitui o desbloqueio: "voltar" retorna ao login
            }
            is AdminPassword.Result.Wrong ->
                _serverUnlock.value = ServerUnlockState("Senha incorreta. Restam ${r.remaining} tentativa(s).")
            is AdminPassword.Result.Locked ->
                _serverUnlock.value = ServerUnlockState("Muitas tentativas. Aguarde ${r.seconds} s.")
        }
    }

    /** Troca de servidor (ADR-024): só sem sessão e sem pendências; testa a conexão antes de salvar. */
    fun saveServer(input: String, restoreDefault: Boolean = false) {
        val url = if (restoreDefault) container.server.buildDefault else when (val r = container.server.normalize(input)) {
            is ServerUrl.Result.Invalid -> { _server.value = _server.value.copy(error = r.reason); return }
            is ServerUrl.Result.Ok -> r.url
        }
        _server.value = _server.value.copy(busy = true, error = null)
        viewModelScope.launch {
            val error = withContext(Dispatchers.IO) { applyServer(url, check = !restoreDefault) }
            _server.value = ServerState(container.server.baseUrl(), container.server.isCustom(), error = error)
            if (error == null) {
                _login.value = LoginState(deviceId = container.session.lastDeviceId() ?: "")
                back()
            }
        }
    }

    private suspend fun applyServer(url: String, check: Boolean): String? {
        if (url == container.server.baseUrl()) return null
        if (_session.value != null) return "Saia da sessão antes de trocar o servidor."
        val open = container.cards.observeOutbox().first().count { it.state != "ACK" } +
            container.cards.observePendingPhotos().first() + container.db.catalog().unsyncedProposals().size
        if (open > 0) return "Há $open pendência(s) para o servidor atual. Sincronize antes de trocar."
        if (check && !container.api.health(url)) return "Não foi possível conectar a $url. Confira o endereço e a rede."
        container.server.save(url)
        container.db.clearAllTables() // projeções do servidor anterior não valem no novo
        container.catalog.clearCache()
        container.vault.clearAll()
        return null
    }
}
