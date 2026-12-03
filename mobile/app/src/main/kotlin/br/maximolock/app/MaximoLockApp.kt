package br.maximolock.app

import android.app.Application
import android.content.Context
import br.maximolock.app.data.api.ApiClient
import br.maximolock.app.data.db.AppDatabase
import br.maximolock.app.data.repo.CardRepository
import br.maximolock.app.data.repo.CatalogRepository
import br.maximolock.app.data.repo.ServerConfig
import br.maximolock.app.data.repo.SessionStore
import br.maximolock.app.data.vault.EvidenceVault
import br.maximolock.app.recognition.EmbeddedRecognizer
import br.maximolock.app.recognition.Recognizer
import br.maximolock.app.security.KeyManager
import br.maximolock.app.sync.SyncEngine
import br.maximolock.app.sync.SyncWorker

/** Composição manual de dependências (sem framework de DI). */
class AppContainer(context: Context) {
    private val keys = KeyManager(context)
    val db: AppDatabase = AppDatabase.open(context, keys)
    val vault = EvidenceVault(context, keys)
    val session = SessionStore(db.kv())
    val server = ServerConfig(context)
    val api = ApiClient({ server.baseUrl() }) { session.token() }
    val catalog = CatalogRepository(db, session)
    val cards = CardRepository(db, vault)
    val recognizer: Recognizer = EmbeddedRecognizer(context)
    val syncEngine = SyncEngine(db, api, session, catalog, vault)
}

class MaximoLockApp : Application() {
    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this)
        SyncWorker.request(this) // retoma fila persistida ao abrir, inclusive após morte do processo
    }
}
