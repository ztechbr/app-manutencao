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
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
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
    data class Conflict(val cardId: String) : Route
}

data class LoginState(val busy: Boolean = false, val error: String? = null, val deviceId: String = "")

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
}
