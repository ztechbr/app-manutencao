package br.maximolock.app

import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import br.maximolock.app.data.db.CardEntity
import br.maximolock.app.data.db.EvidenceState
import br.maximolock.app.ui.AppViewModel
import br.maximolock.app.ui.RecordViewModel
import br.maximolock.app.ui.Route
import br.maximolock.app.ui.screens.CameraScreen
import br.maximolock.app.ui.screens.CardsScreen
import br.maximolock.app.ui.screens.ChooseTypeScreen
import br.maximolock.app.ui.screens.ConflictScreen
import br.maximolock.app.ui.screens.DetailScreen
import br.maximolock.app.ui.screens.HomeScreen
import br.maximolock.app.ui.screens.ImageReviewScreen
import br.maximolock.app.ui.screens.LocateScreen
import br.maximolock.app.ui.screens.LoginScreen
import br.maximolock.app.ui.screens.PendingScreen
import br.maximolock.app.ui.screens.PickerScreen
import br.maximolock.app.ui.screens.ProvisionalScreen
import br.maximolock.app.ui.screens.ReadingScreen
import br.maximolock.app.ui.screens.ReviewScreen
import br.maximolock.app.ui.screens.SavedScreen
import br.maximolock.app.ui.screens.ServerScreen
import br.maximolock.app.ui.screens.ServerUnlockScreen
import br.maximolock.app.ui.screens.SessionExpiredScreen
import br.maximolock.app.ui.theme.MaximoLockTheme
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    private val app: AppViewModel by viewModels()
    private val record: RecordViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Fotos e dados operacionais fora de capturas de tela e da lista de recentes.
        window.setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE)
        setContent { MaximoLockTheme { AppNav(app, record) } }
    }
}

@Composable
private fun AppNav(app: AppViewModel, record: RecordViewModel) {
    val route by app.route.collectAsState()
    val session by app.session.collectAsState()
    val rs by record.state.collectAsState()
    val cards by app.cards.collectAsState()
    val outbox by app.outbox.collectAsState()
    val pendingEvents by app.pendingEvents.collectAsState()
    val pendingPhotos by app.pendingPhotos.collectAsState()
    val scope = rememberCoroutineScope()
    var found by remember { mutableStateOf<List<CardEntity>>(emptyList()) }
    var photoCount by remember { mutableIntStateOf(0) }
    var captured by remember { mutableStateOf<ByteArray?>(null) }
    var finalPhotoSaved by remember { mutableStateOf(false) }
    val repo = app.container.cards
    BackHandler(enabled = route != Route.Home && route != Route.Login) { app.back() }

    when (val r = route) {
        Route.Login -> LoginScreen(app.login.collectAsState().value, app.serverAddress(), app::openServer) { u, p, d ->
            app.signIn(u, p, d)
        }
        Route.ServerUnlock -> ServerUnlockScreen(app.serverUnlock.collectAsState().value, app::unlockServer, app::back)
        Route.Server -> ServerScreen(app.server.collectAsState().value, app.container.server.buildDefault,
            onSave = { app.saveServer(it) }, onDefault = { app.saveServer("", restoreDefault = true) }, onBack = app::back)
        Route.SessionExpired -> SessionExpiredScreen(pendingEvents) { app.signOut() }
        Route.Home -> session?.let { s ->
            HomeScreen(s, pendingEvents, pendingPhotos,
                onOpen = { if (app.guardSession()) app.go(Route.ChooseType) },
                onUnlock = { if (app.guardSession()) app.go(Route.Locate) },
                onCards = { app.go(Route.Cards) }, onPending = { app.go(Route.Pending) },
                onSync = { app.syncNow() }, onLogout = { app.signOut() })
        }
        Route.ChooseType -> ChooseTypeScreen({ record.startOpening(it); app.go(Route.Camera) }, app::back)
        Route.Camera -> CameraScreen(
            onCaptured = { captured = it; app.go(Route.ImageReview) },
            onManual = { app.go(Route.Review) }, onBack = app::back)
        Route.ImageReview -> ImageReviewScreen(captured,
            onUse = { captured?.let { bytes -> record.usePhoto(bytes) { app.go(Route.Reading) } } },
            onRetake = app::back, onBack = app::back)
        Route.Reading -> ReadingScreen(rs, onStart = { record.read { app.replace(Route.Review) } },
            onCancel = { record.cancelRead(); app.replace(Route.Review) })
        Route.Review -> ReviewScreen(rs, record::setSerial, record::setLacre, record::setOs, record::confirmDate,
            onPick = { app.go(Route.Picker(it)) },
            onSave = {
                val s = session
                if (s != null && app.guardSession()) record.save(s) { id ->
                    app.home()
                    app.go(if (rs.mode == br.maximolock.app.ui.Mode.OPENING) Route.OpeningDone(id) else Route.UnlockDone(id))
                }
            }, onBack = app::back, onCancelar = app::home)
        is Route.Picker -> PickerScreen(r.field, rs.suggestions[r.field].orEmpty(),
            onQuery = { q -> session?.let { record.suggest(r.field, q, it) } },
            onChoose = { record.choose(r.field, it); app.back() },
            onPropose = { app.go(Route.Provisional(r.field, it)) }, onBack = app::back)
        is Route.Provisional -> ProvisionalScreen(r.field, r.query, onSubmit = { v, m ->
            session?.let { s -> record.propose(r.field, v, m, s) { app.back(); app.back() } }
        }, onBack = app::back)
        is Route.OpeningDone -> SavedScreen(false, app::home) { app.go(Route.Detail(r.cardId)) }
        is Route.UnlockDone -> SavedScreen(true, app::home) { app.go(Route.Detail(r.cardId)) }
        Route.Cards -> CardsScreen(cards, { app.go(Route.Detail(it)) }, app::back)
        Route.Locate -> LocateScreen(found, onSearch = { q -> scope.launch { found = if (q.isBlank()) repo.openCards() else repo.search(q) } },
            onChoose = { record.startUnlock(it); app.go(Route.Camera) }, onBack = app::back)
        is Route.Detail -> {
            val card = cards.firstOrNull { it.id == r.cardId }
            LaunchedEffect(r.cardId, card?.baixaConfirmada) {
                val photos = repo.evidences(r.cardId)
                photoCount = photos.size
                finalPhotoSaved = photos.any { it.phase == "FINAL" && it.state != EvidenceState.ERRO }
            }
            DetailScreen(card, photoCount, finalPhotoSaved, canRecord = session?.canRecord == true,
                onFinalPhoto = { if (app.guardSession()) app.go(Route.FinalCamera(r.cardId)) },
                onUnlock = { if (card != null && app.guardSession()) { record.startUnlock(card); app.go(Route.Camera) } },
                onConflict = { app.go(Route.Conflict(r.cardId)) }, onBack = app::back)
        }
        is Route.FinalCamera -> CameraScreen(
            onCaptured = { captured = it; app.go(Route.FinalReview(r.cardId)) },
            onManual = null, onBack = app::back)
        is Route.FinalReview -> ImageReviewScreen(captured,
            onUse = {
                val bytes = captured
                if (bytes != null && app.guardSession()) {
                    captured = null // um toque só: não duplica a foto
                    scope.launch {
                        repo.addFinalPhoto(r.cardId, bytes)
                        app.syncNow()
                        app.back(); app.back()
                    }
                }
            },
            onRetake = app::back, onBack = app::back)
        Route.Pending -> PendingScreen(outbox, app::syncNow, { app.go(Route.Detail(it)) }, app::back)
        is Route.Conflict -> ConflictScreen(cards.firstOrNull { it.id == r.cardId }, app::back)
    }
}
