package br.maximolock.domain

import java.security.MessageDigest

/**
 * JSON canônico idêntico ao do servidor (backend/maximolock/domain/canonical.py): chaves ordenadas,
 * separadores sem espaço, UTF-8 literal e escapes iguais ao json.dumps(ensure_ascii=False). Sem float.
 */
object CanonicalJson {
    fun encode(value: Any?): String = StringBuilder().also { write(it, value) }.toString()

    private fun write(sb: StringBuilder, value: Any?) {
        when (value) {
            null -> sb.append("null")
            is Boolean -> sb.append(if (value) "true" else "false")
            is Int, is Long -> sb.append(value.toString())
            is Float, is Double -> throw IllegalArgumentException("ponto flutuante não permitido no contrato")
            is String -> string(sb, value)
            is Map<*, *> -> {
                sb.append('{')
                value.entries.sortedBy { it.key as String }.forEachIndexed { i, e ->
                    if (i > 0) sb.append(',')
                    string(sb, e.key as String)
                    sb.append(':')
                    write(sb, e.value)
                }
                sb.append('}')
            }
            is List<*> -> {
                sb.append('[')
                value.forEachIndexed { i, item -> if (i > 0) sb.append(','); write(sb, item) }
                sb.append(']')
            }
            else -> throw IllegalArgumentException("tipo não suportado: ${value::class.simpleName}")
        }
    }

    private fun string(sb: StringBuilder, s: String) {
        sb.append('"')
        for (ch in s) {
            when (ch) {
                '"' -> sb.append("\\\"")
                '\\' -> sb.append("\\\\")
                '\n' -> sb.append("\\n")
                '\r' -> sb.append("\\r")
                '\t' -> sb.append("\\t")
                '\b' -> sb.append("\\b")
                '\u000C' -> sb.append("\\f")
                else -> if (ch < ' ') sb.append(String.format("\\u%04x", ch.code)) else sb.append(ch)
            }
        }
        sb.append('"')
    }

    fun contentHash(cardId: String, baseVersion: Int, type: String, occurredAt: String, payload: Map<String, Any?>): String {
        val content = mapOf("baseVersion" to baseVersion, "cardId" to cardId, "occurredAt" to occurredAt,
            "payload" to payload, "type" to type)
        return sha256Hex(encode(content).toByteArray(Charsets.UTF_8))
    }

    fun sha256Hex(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
}
