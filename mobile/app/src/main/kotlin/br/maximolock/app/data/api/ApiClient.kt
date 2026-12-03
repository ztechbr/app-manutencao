package br.maximolock.app.data.api

import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID

/** Falhas distintas: transitória (retry), autenticação (re-login), permissão/validação (ação do usuário). */
sealed class ApiException(message: String) : Exception(message) {
    class Transient(message: String) : ApiException(message)
    class Unauthorized(message: String) : ApiException(message)
    class Forbidden(message: String) : ApiException(message)
    class Rejected(val code: Int, message: String) : ApiException(message)
}

/** Cliente da API interna (HTTPS em produção; validação de certificado padrão do sistema, sem bypass). */
class ApiClient(private val baseUrl: () -> String, private val tokenProvider: suspend () -> String?) {

    private fun open(path: String, method: String, token: String?): HttpURLConnection {
        val conn = URL(baseUrl() + path).openConnection() as HttpURLConnection
        conn.requestMethod = method
        conn.connectTimeout = 8000
        conn.readTimeout = 20000
        conn.setRequestProperty("Accept", "application/json")
        token?.let { conn.setRequestProperty("Authorization", "Bearer $it") }
        return conn
    }

    private fun read(conn: HttpURLConnection): String {
        val code = try { conn.responseCode } catch (e: IOException) { throw ApiException.Transient(e.message ?: "rede") }
        val body = (if (code < 400) conn.inputStream else conn.errorStream)?.bufferedReader()?.use { it.readText() } ?: ""
        val message = runCatching { JSONObject(body).optJSONObject("detail")?.optString("errorCode") }.getOrNull() ?: body.take(120)
        when {
            code in 200..299 -> return body
            code == 401 -> throw ApiException.Unauthorized(message)
            code == 403 -> throw ApiException.Forbidden(message)
            code == 429 || code >= 500 -> throw ApiException.Transient("HTTP $code")
            else -> throw ApiException.Rejected(code, message)
        }
    }

    private fun send(path: String, method: String, token: String?, json: JSONObject?): String {
        val conn = open(path, method, token)
        try {
            if (json != null) {
                conn.doOutput = true
                conn.setRequestProperty("Content-Type", "application/json; charset=utf-8")
                conn.outputStream.use { it.write(json.toString().toByteArray(Charsets.UTF_8)) }
            }
            return read(conn)
        } catch (e: IOException) {
            throw ApiException.Transient(e.message ?: "rede indisponível")
        } finally {
            conn.disconnect()
        }
    }

    /** Teste de conexão com um endereço candidato, antes de salvá-lo (ADR-008). */
    fun health(candidate: String): Boolean {
        val conn = URL("$candidate/api/v1/health").openConnection() as HttpURLConnection
        conn.connectTimeout = 8000
        conn.readTimeout = 8000
        return try {
            conn.responseCode == 200 && conn.inputStream.bufferedReader().use { it.readText() }.contains("\"ok\"")
        } catch (e: IOException) {
            false
        } finally {
            conn.disconnect()
        }
    }

    fun login(login: String, password: String, deviceId: String, appVersion: String): JSONObject =
        JSONObject(send("/api/v1/auth/login", "POST", null, JSONObject()
            .put("login", login).put("password", password).put("channel", "MOBILE")
            .put("deviceId", deviceId).put("appVersion", appVersion)))

    suspend fun postEvents(events: JSONArray): JSONArray =
        JSONObject(send("/api/v1/sync/events", "POST", tokenProvider(), JSONObject().put("events", events)))
            .getJSONArray("results")

    suspend fun catalogs(cursor: Long): JSONObject =
        JSONObject(send("/api/v1/catalogs?cursor=$cursor&limit=1000", "GET", tokenProvider(), null))

    suspend fun changes(cursor: Long): JSONObject =
        JSONObject(send("/api/v1/sync/changes?cursor=$cursor", "GET", tokenProvider(), null))

    suspend fun proposal(body: JSONObject): JSONObject =
        JSONObject(send("/api/v1/catalog-proposals", "POST", tokenProvider(), body))

    /** Upload multipart com hash; ACK independente do evento (ADR-003). */
    suspend fun uploadEvidence(id: String, cardId: String, phase: String, sha256: String, bytes: ByteArray): JSONObject {
        val boundary = "ml-" + UUID.randomUUID()
        val conn = open("/api/v1/evidence", "POST", tokenProvider())
        try {
            conn.doOutput = true
            conn.setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
            conn.outputStream.use { out ->
                fun field(name: String, value: String) = out.write(
                    "--$boundary\r\nContent-Disposition: form-data; name=\"$name\"\r\n\r\n$value\r\n".toByteArray())
                field("evidenceId", id); field("cardId", cardId); field("phase", phase); field("sha256", sha256)
                out.write(("--$boundary\r\nContent-Disposition: form-data; name=\"file\"; filename=\"$id.jpg\"\r\n" +
                    "Content-Type: application/octet-stream\r\n\r\n").toByteArray())
                out.write(bytes)
                out.write("\r\n--$boundary--\r\n".toByteArray())
            }
            return JSONObject(read(conn))
        } catch (e: IOException) {
            throw ApiException.Transient(e.message ?: "rede indisponível")
        } finally {
            conn.disconnect()
        }
    }
}
