package br.maximolock.domain

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Test
import java.io.File
import java.time.OffsetDateTime
import java.time.ZoneId

/** Mesmos vetores de contracts/fixtures usados pelo Python e pelo JavaScript. */
class ContractFixturesTest {
    private val dir = File(System.getProperty("contracts.dir"))

    private fun load(name: String) = JSONObject(File(dir, name).readText(Charsets.UTF_8))

    private fun toKotlin(value: Any?): Any? = when (value) {
        JSONObject.NULL, null -> null
        is JSONObject -> value.keySet().associateWith { toKotlin(value.get(it)) }
        is JSONArray -> (0 until value.length()).map { toKotlin(value.get(it)) }
        else -> value
    }

    private fun JSONObject.optStr(key: String): String? = if (isNull(key)) null else getString(key)

    @Test
    fun tagLevels() {
        val cases = load("tags.json").getJSONArray("cases")
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val shape = TagRules.classify(c.getString("input"))
            assertEquals(c.getString("input"), c.optStr("level"), shape.level?.name)
            assertEquals(c.optStr("parent"), shape.parent)
            assertEquals(c.optStr("area"), shape.area)
        }
    }

    @Test
    fun matricula() {
        val cases = load("matricula.json").getJSONArray("cases")
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            assertEquals(c.getString("input"), c.optStr("normalized"), Matricula.normalize(c.getString("input")))
        }
    }

    @Test
    fun civilWindow() {
        val data = load("dashboard_window.json")
        val zone = ZoneId.of(data.getString("timezone"))
        val scenarios = data.getJSONArray("scenarios")
        for (i in 0 until scenarios.length()) {
            val s = scenarios.getJSONObject(i)
            val now = OffsetDateTime.parse(s.getString("now"))
            val cards = s.getJSONArray("cards")
            for (j in 0 until cards.length()) {
                val c = cards.getJSONObject(j)
                val unlock = c.optStr("unlockAt")?.let { OffsetDateTime.parse(it) }
                val got = CivilWindow.classify(now, zone, unlock, c.getBoolean("confirmed"))
                assertEquals("${s.getString("id")}/${c.getString("id")}", c.getString("expected"), got.name)
            }
        }
    }

    @Test
    fun rankingVectors() {
        val data = load("ranking.json")
        val tags = data.getJSONArray("tags").let { a -> (0 until a.length()).map { a.getJSONObject(it) } }
            .map { Candidate(it.getString("id"), it.getString("code")) }
        val people = data.getJSONArray("people").let { a -> (0 until a.length()).map { a.getJSONObject(it) } }
            .map { Candidate(it.getString("id"), it.getString("name"), it.optStr("matricula")) }
        fun check(key: String, rank: (String) -> List<Scored>) {
            val qs = data.getJSONArray(key)
            for (i in 0 until qs.length()) {
                val q = qs.getJSONObject(i)
                val expected = q.getJSONArray("expected").let { a -> (0 until a.length()).map { a.getString(it) } }
                assertEquals(q.getString("query"), expected, rank(q.getString("query")).map { it.id })
            }
        }
        check("tagQueries") { Ranking.rankTags(it, tags) }
        check("peopleQueries") { Ranking.rankPeople(it, people) }
    }

    @Test
    fun canonicalHash() {
        val cases = load("canonical_hash.json").getJSONArray("cases")
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val e = c.getJSONObject("event")
            @Suppress("UNCHECKED_CAST")
            val payload = toKotlin(e.getJSONObject("payload")) as Map<String, Any?>
            assertEquals(c.getString("canonicalPayload"), CanonicalJson.encode(payload))
            val hash = CanonicalJson.contentHash(e.getString("cardId"), e.getInt("baseVersion"), e.getString("type"),
                e.getString("occurredAt"), payload)
            assertEquals(c.getString("id"), c.getString("sha256"), hash)
        }
    }
}
