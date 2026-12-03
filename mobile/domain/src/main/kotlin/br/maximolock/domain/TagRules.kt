package br.maximolock.domain

/** Hierarquia de TAGs (RF21/RN10). Classificação sintática; não prova existência no cadastro. */
enum class TagLevel { AREA, EQUIPAMENTO, DISPOSITIVO }

data class TagShape(val key: String, val level: TagLevel?, val parent: String?, val area: String?)

object TagRules {
    private val area = Regex("[A-Z][0-9]")
    private val equip = Regex("[A-Z][0-9][A-Z][0-9]{2}")
    private val device = Regex("[A-Z][0-9][A-Z][0-9]{2}[A-Z][A-Z0-9]*")

    /** Apara e converte para maiúsculas; não remove separadores internos. */
    fun searchKey(raw: String): String = raw.trim().uppercase(java.util.Locale.ROOT)

    fun classify(raw: String): TagShape {
        val key = searchKey(raw)
        return when {
            area.matches(key) -> TagShape(key, TagLevel.AREA, null, key)
            equip.matches(key) -> TagShape(key, TagLevel.EQUIPAMENTO, key.take(2), key.take(2))
            device.matches(key) -> TagShape(key, TagLevel.DISPOSITIVO, key.take(5), key.take(2))
            else -> TagShape(key, null, null, null)
        }
    }
}

/** Matrícula: exatamente quatro dígitos ASCII, sempre texto (RN09). Nunca completa zeros. */
object Matricula {
    fun normalize(raw: String?): String? {
        val value = raw?.trim() ?: return null
        return if (value.length == 4 && value.all { it in '0'..'9' }) value else null
    }
}
