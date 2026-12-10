package br.maximolock.app.data.repo

import br.maximolock.app.data.db.KvDao
import br.maximolock.app.data.db.KvEntity
import org.json.JSONObject
import java.time.OffsetDateTime
import java.util.Base64

data class OfflineSession(
    val userId: String,
    val name: String,
    val role: String,
    val sites: List<String>,
    val deviceId: String,
    val grantId: String,
    val grantExpiresAt: OffsetDateTime,
) {
    val siteId: String get() = sites.first()
    fun isValid(now: OffsetDateTime): Boolean = now.isBefore(grantExpiresAt)
    val canRecord: Boolean get() = role == "OPERADOR" || role == "ADMIN"
}

/**
 * Sessão provisionada: token de API e concessão offline assinada pelo servidor (ADR-006). A senha nunca é
 * persistida. O banco que guarda estes valores é cifrado (SQLCipher).
 */
class SessionStore(private val kv: KvDao) {
    suspend fun save(login: JSONObject, deviceId: String) {
        val grant = login.getString("offlineGrant")
        val claims = JSONObject(String(Base64.getUrlDecoder().decode(grant.substringBefore('.'))))
        val user = login.getJSONObject("user")
        val sites = user.getJSONArray("sites").let { a -> (0 until a.length()).map { a.getString(it) } }
        val info = JSONObject().put("userId", user.getString("id")).put("name", user.getString("name"))
            .put("role", user.getString("role")).put("sites", org.json.JSONArray(sites)).put("deviceId", deviceId)
            .put("grantId", claims.getString("gid")).put("grantExpiresAt", login.getString("grantExpiresAt"))
        kv.put(KvEntity("session", info.toString()))
        kv.put(KvEntity("token", login.getString("token")))
        kv.put(KvEntity("grant", grant))
        kv.put(KvEntity("deviceId", deviceId))
    }

    suspend fun current(): OfflineSession? {
        val raw = kv.get("session") ?: return null
        val o = JSONObject(raw)
        val sites = o.getJSONArray("sites").let { a -> (0 until a.length()).map { a.getString(it) } }
        return OfflineSession(o.getString("userId"), o.getString("name"), o.getString("role"), sites,
            o.getString("deviceId"), o.getString("grantId"), OffsetDateTime.parse(o.getString("grantExpiresAt")))
    }

    suspend fun token(): String? = kv.get("token")
    suspend fun lastDeviceId(): String? = kv.get("deviceId")

    /** Token de API rejeitado: exige novo login online, sem apagar fila, fotos ou rascunhos. */
    suspend fun invalidateToken() = kv.delete("token")

    suspend fun logout() {
        kv.delete("token")
        kv.delete("session")
        kv.delete("grant")
    }

    suspend fun cursor(name: String): Long = kv.get("cursor:$name")?.toLongOrNull() ?: 0L
    suspend fun setCursor(name: String, value: Long) = kv.put(KvEntity("cursor:$name", value.toString()))
}
