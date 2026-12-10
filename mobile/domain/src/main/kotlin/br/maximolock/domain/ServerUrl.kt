package br.maximolock.domain

import java.net.URI

/**
 * Endereço do servidor configurado no aparelho (ADR-024). Aceita somente origem (esquema + host + porta):
 * sem caminho, credenciais, consulta ou fragmento. HTTPS obrigatório; HTTP só em build de depuração.
 */
object ServerUrl {
    sealed interface Result {
        data class Ok(val url: String) : Result
        data class Invalid(val reason: String) : Result
    }

    fun normalize(input: String, allowHttp: Boolean): Result {
        val raw = input.trim()
        if (raw.isEmpty()) return Result.Invalid("Informe o endereço do servidor.")
        if (raw.any { it.isWhitespace() }) return Result.Invalid("O endereço não pode conter espaços.")
        // "https:" ou "mailto:x" sem "//" não são host:porta; só "servidor:8443" pode vir sem esquema.
        if ("://" !in raw && Regex("^[A-Za-z][A-Za-z0-9+.-]*:([^0-9]|$)").containsMatchIn(raw)) {
            return Result.Invalid("Endereço inválido.")
        }
        val withScheme = if ("://" in raw) raw else "https://$raw"
        val uri = runCatching { URI(withScheme) }.getOrNull() ?: return Result.Invalid("Endereço inválido.")
        val scheme = uri.scheme?.lowercase()
        if (scheme != "https" && !(allowHttp && scheme == "http")) {
            return Result.Invalid("Use um endereço https://.")
        }
        val host = uri.host?.lowercase()
        if (host.isNullOrEmpty()) return Result.Invalid("Endereço sem nome de servidor.")
        if (uri.rawUserInfo != null) return Result.Invalid("Não inclua usuário ou senha no endereço.")
        if (!(uri.rawPath.isNullOrEmpty() || uri.rawPath == "/") || uri.rawQuery != null || uri.rawFragment != null) {
            return Result.Invalid("Informe só o endereço do servidor, sem caminho (ex.: https://servidor.exemplo).")
        }
        val port = uri.port
        if (port == 0 || port > 65535) return Result.Invalid("Porta inválida.")
        val defaultPort = (scheme == "https" && port == 443) || (scheme == "http" && port == 80)
        val portPart = if (port == -1 || defaultPort) "" else ":$port"
        return Result.Ok("$scheme://$host$portPart")
    }
}
