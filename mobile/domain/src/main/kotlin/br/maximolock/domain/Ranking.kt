package br.maximolock.domain

import java.text.Normalizer
import java.util.Locale

/** Ranking determinístico (contracts/ranking.md). Ordena sugestões; nunca confirma um campo. */
data class Candidate(val id: String, val label: String, val matricula: String? = null)

data class Scored(val id: String, val score: Int)

object Ranking {
    const val LIMIT = 3
    private val confusion = setOf("O0", "Q0", "D0", "I1", "L1", "Z2", "S5", "G6", "B8")
    private val toDigit = mapOf('O' to '0', 'Q' to '0', 'D' to '0', 'I' to '1', 'L' to '1', 'Z' to '2',
        'S' to '5', 'G' to '6', 'B' to '8')
    private val toLetter = mapOf('0' to 'O', '1' to 'I', '2' to 'Z', '5' to 'S', '6' to 'G', '8' to 'B')
    private val combining = Regex("\\p{Mn}+")

    fun normText(raw: String): String {
        var s = combining.replace(Normalizer.normalize(raw, Normalizer.Form.NFD), "").uppercase(Locale.ROOT)
        for (sep in listOf(".", ",", ";")) s = s.replace(sep, " ")
        return s.trim().split(Regex("\\s+")).filter { it.isNotEmpty() }.joinToString(" ")
    }

    fun normTag(raw: String): String = raw.trim().uppercase(Locale.ROOT)

    fun fixTag(q: String): String {
        val pattern = when {
            q.length == 2 -> "LD"
            q.length == 5 -> "LDLDD"
            q.length >= 6 -> "LDLDDL"
            else -> ""
        }
        return q.mapIndexed { i, ch ->
            when (pattern.getOrNull(i)) {
                'D' -> toDigit[ch] ?: ch
                'L' -> toLetter[ch] ?: ch
                else -> ch
            }
        }.joinToString("")
    }

    private fun isConfusion(a: Char, b: Char) = "$a$b" in confusion || "$b$a" in confusion

    fun weightedOsa(a: String, b: String, useConfusion: Boolean): Int {
        val d = Array(a.length + 1) { IntArray(b.length + 1) }
        for (i in 0..a.length) d[i][0] = 2 * i
        for (j in 0..b.length) d[0][j] = 2 * j
        for (i in 1..a.length) for (j in 1..b.length) {
            val sub = when {
                a[i - 1] == b[j - 1] -> 0
                useConfusion && isConfusion(a[i - 1], b[j - 1]) -> 1
                else -> 2
            }
            var best = minOf(d[i - 1][j] + 2, d[i][j - 1] + 2, d[i - 1][j - 1] + sub)
            if (i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1]) best = minOf(best, d[i - 2][j - 2] + 2)
            d[i][j] = best
        }
        return d[a.length][b.length]
    }

    fun similarity(q: String, c: String, useConfusion: Boolean): Int {
        val m = maxOf(q.length, c.length)
        if (m == 0) return 0
        // Tamanhos muito diferentes: a pontuação seria zero de qualquer forma; evita a conta.
        if (10 * kotlin.math.abs(q.length - c.length) > 4 * m) return 0
        val d2 = weightedOsa(q, c, useConfusion)
        return if (10 * (2 * m - d2) >= 12 * m) (700 * (2 * m - d2)) / (2 * m) else 0
    }

    fun scoreTag(query: String, code: String): Int {
        val q = normTag(query)
        val c = normTag(code)
        return when {
            q.isEmpty() -> 0
            c == q -> 1000
            fixTag(q) == c -> 900
            q.length >= 2 && c.startsWith(q) -> 800 - (c.length - q.length)
            else -> similarity(q, c, true)
        }
    }

    private fun tokensInOrder(query: List<String>, name: List<String>): Boolean {
        var pos = 0
        for (token in query) {
            while (pos < name.size && !name[pos].startsWith(token)) pos++
            if (pos == name.size) return false
            pos++
        }
        return true
    }

    fun scorePerson(query: String, name: String, matricula: String?): Int {
        val raw = query.trim()
        if (raw.isEmpty()) return 0
        if (raw.all { it in '0'..'9' }) {
            if (matricula == null || raw.length > 4) return 0
            if (raw == matricula) return if (raw.length == 4) 1000 else 0
            return if (raw.length < 4 && matricula.startsWith(raw)) 800 - (4 - raw.length) else 0
        }
        val q = normText(raw)
        val n = normText(name)
        if (q.isEmpty()) return 0
        if (q == n) return 1000
        val qt = q.split(" ")
        val nt = n.split(" ")
        if (tokensInOrder(qt, nt)) return 850 - 10 * (nt.size - qt.size)
        return similarity(q, n, false)
    }

    private fun rank(items: List<Triple<Int, String, String>>, limit: Int): List<Scored> =
        items.filter { it.first > 0 }
            .sortedWith(compareBy<Triple<Int, String, String>>({ -it.first }, { it.second }, { it.third }))
            .take(limit).map { Scored(it.third, it.first) }

    fun rankTags(query: String, catalog: List<Candidate>, limit: Int = LIMIT): List<Scored> {
        val q = normTag(query)
        val fixed = fixTag(q)
        val direct = catalog.filter {
            val c = normTag(it.label)
            c == q || c == fixed || (q.length >= 2 && c.startsWith(q))
        }
        // Igual, corrigido ou prefixo pontua acima de qualquer semelhança: com a lista já cheia, não compare o resto.
        val pool = if (limit > 0 && direct.size >= limit) direct else catalog
        return rank(pool.map { Triple(scoreTag(query, it.label), normTag(it.label), it.id) }, limit)
    }

    fun rankPeople(query: String, catalog: List<Candidate>, limit: Int = LIMIT): List<Scored> =
        rank(catalog.map { Triple(scorePerson(query, it.label, it.matricula), normText(it.label), it.id) }, limit)
}
