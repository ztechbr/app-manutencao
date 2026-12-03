package br.maximolock.domain

import java.time.LocalDate
import java.time.LocalTime
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.ZonedDateTime

enum class CardType(val label: String) { ELETRICO("Bloqueio elétrico"), MECANICO("Bloqueio mecânico"), FORCE("Cartão FORCE") }

enum class DocState { RASCUNHO, ABERTURA_REGISTRADA, DESBLOQUEIO_REGISTRADO }

enum class Presentation { DESTAQUE, NEUTRO, HISTORICO }

/** Classificação do painel (RF11/RN06) — mesma regra do servidor; o cliente apenas exibe o que o servidor confirma. */
object CivilWindow {
    fun classify(now: OffsetDateTime, zone: ZoneId, unlockAt: OffsetDateTime?, confirmed: Boolean): Presentation {
        if (!confirmed || unlockAt == null || unlockAt.isAfter(now)) return Presentation.DESTAQUE
        val today: LocalDate = now.atZoneSameInstant(zone).toLocalDate()
        val start = ZonedDateTime.of(today.minusDays(2), LocalTime.MIDNIGHT, zone).toInstant()
        val end = ZonedDateTime.of(today.plusDays(1), LocalTime.MIDNIGHT, zone).toInstant()
        val at = unlockAt.toInstant()
        return if (!at.isBefore(start) && at.isBefore(end)) Presentation.NEUTRO else Presentation.HISTORICO
    }
}

/** Valores catalogados confirmados pelo usuário (entidade oficial ou proposta provisória). */
data class FieldRef(
    val value: String,
    val entityId: String? = null,
    val proposalId: String? = null,
    val raw: String? = null,
    val origin: String = "MANUAL",
    val catalogVersion: Long? = null,
    val level: String? = null,
) {
    val provisional: Boolean get() = entityId == null && proposalId != null

    fun toPayload(): Map<String, Any?> = mapOf("value" to value, "entityId" to entityId, "proposalId" to proposalId,
        "raw" to raw, "origin" to origin, "catalogVersion" to catalogVersion, "level" to level)
}

data class ValidationIssue(val field: String, val message: String)

/** Validação local antes de salvar; o servidor revalida tudo (princípio X). */
object CardRules {
    fun validateOpening(serial: String, tag: FieldRef?, solicitante: FieldRef?, dateConfirmed: Boolean): List<ValidationIssue> =
        buildList {
            if (serial.isBlank()) add(ValidationIssue("serial", "Informe o número do cartão"))
            if (tag == null) add(ValidationIssue("tag", "Selecione ou proponha a TAG"))
            if (solicitante == null) add(ValidationIssue("solicitante", "Selecione ou proponha o solicitante"))
            if (!dateConfirmed) add(ValidationIssue("data", "Confirme data e hora"))
        }

    fun validateUnlock(openedAt: OffsetDateTime, unlockAt: OffsetDateTime, dateConfirmed: Boolean): List<ValidationIssue> =
        buildList {
            if (!dateConfirmed) add(ValidationIssue("data", "Confirme data e hora do desbloqueio"))
            if (unlockAt.isBefore(openedAt)) add(ValidationIssue("data", "Data anterior à abertura"))
        }
}
