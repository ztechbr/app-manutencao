package br.maximolock.app.data.repo

import androidx.room.withTransaction
import br.maximolock.app.data.db.AppDatabase
import br.maximolock.app.data.db.DepartmentEntity
import br.maximolock.app.data.db.PersonEntity
import br.maximolock.app.data.db.ProposalEntity
import br.maximolock.app.data.db.TagEntity
import br.maximolock.domain.Candidate
import br.maximolock.domain.Ranking
import br.maximolock.domain.TagRules
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

/** Sugestão exibida em botão grande: rótulo e contexto (matrícula, departamento, nível, descrição). */
data class Suggestion(val id: String, val title: String, val detail: String, val level: String? = null, val provisional: Boolean = false)

/** Catálogo local para busca/ranking offline (RF20/RF21): nenhuma chamada de rede durante o registro. */
class CatalogRepository(private val db: AppDatabase, private val session: SessionStore) {
    private val dao = db.catalog()

    private fun JSONArray.objects() = (0 until length()).map { getJSONObject(it) }
    private fun JSONObject.str(key: String): String? = if (isNull(key)) null else optString(key)

    /** Aplica a página de delta e o cursor numa única transação; em falha mantém o catálogo anterior. */
    suspend fun applyDelta(page: JSONObject): Boolean {
        val items = page.getJSONObject("items")
        db.withTransaction {
            dao.upsertPeople(items.getJSONArray("people").objects().map {
                PersonEntity(it.getString("id"), it.getString("siteId"), it.getString("name"), it.str("matricula"),
                    it.str("departmentId"), it.getString("status"), it.getInt("version"))
            })
            dao.upsertTags(items.getJSONArray("tags").objects().map {
                TagEntity(it.getString("id"), it.getString("siteId"), it.getString("tag"), it.str("level"),
                    it.str("parentId"), it.getString("description"), it.getString("status"), it.getInt("version"))
            })
            dao.upsertDepartments(items.getJSONArray("departments").objects().map {
                DepartmentEntity(it.getString("id"), it.getString("siteId"), it.getString("code"), it.getString("name"),
                    it.getString("status"), it.getInt("version"))
            })
            dao.upsertProposals(items.getJSONArray("proposals").objects().map {
                ProposalEntity(it.getString("id"), it.getString("siteId"), it.getString("kind"), it.getString("value"),
                    it.optJSONObject("details")?.toString() ?: "{}", it.getString("status"), it.str("officialId"), true)
            })
            session.setCursor("catalog", page.getLong("nextCursor"))
        }
        return page.optBoolean("hasMore")
    }

    suspend fun tagSuggestions(siteId: String, query: String, limit: Int = Ranking.LIMIT): List<Suggestion> {
        val tags = dao.tags(siteId).associateBy { it.id }
        return Ranking.rankTags(query, tags.values.map { Candidate(it.id, it.tag) }, limit).map {
            val t = tags.getValue(it.id)
            Suggestion(t.id, t.tag, "${t.description} · ${levelLabel(t.level)}", t.level)
        }
    }

    suspend fun peopleSuggestions(siteId: String, query: String, limit: Int = Ranking.LIMIT): List<Suggestion> {
        val people = dao.people(siteId).associateBy { it.id }
        val depts = dao.departments(siteId).associateBy { it.id }
        return Ranking.rankPeople(query, people.values.map { Candidate(it.id, it.name, it.matricula) }, limit).map {
            val p = people.getValue(it.id)
            val mat = p.matricula?.let { m -> "Matrícula $m" } ?: "Sem matrícula"
            Suggestion(p.id, p.name, "$mat · ${p.departmentId?.let { d -> depts[d]?.name } ?: "—"}")
        }
    }

    suspend fun departmentSuggestions(siteId: String, query: String): List<Suggestion> {
        val depts = dao.departments(siteId)
        val q = Ranking.normText(query)
        return depts.filter { q.isEmpty() || Ranking.normText(it.name).contains(q) || it.code.uppercase().startsWith(q) }
            .take(if (q.isEmpty()) 50 else Ranking.LIMIT).map { Suggestion(it.id, it.name, it.code) }
    }

    /** Proposta provisória local; enviada ao servidor pelo sync, validada pelo administrador (RF03). */
    suspend fun propose(siteId: String, kind: String, value: String, details: JSONObject): Suggestion {
        val id = UUID.randomUUID().toString()
        if (kind == "TAG") details.put("levelSintatico", TagRules.classify(value).level?.name ?: "FORA_DO_PADRAO")
        dao.upsertProposals(listOf(ProposalEntity(id, siteId, kind, value.trim(), details.toString(), "PENDENTE", null, false)))
        return Suggestion(id, value.trim(), "Proposta provisória — pendente de validação", provisional = true)
    }

    suspend fun isEmpty(): Boolean = dao.tagCount() == 0

    companion object {
        fun levelLabel(level: String?) = when (level) {
            "AREA" -> "Área"
            "EQUIPAMENTO" -> "Equipamento"
            "DISPOSITIVO" -> "Dispositivo"
            else -> "Fora do padrão"
        }
    }
}
