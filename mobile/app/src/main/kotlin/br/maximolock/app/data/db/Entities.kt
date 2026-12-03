package br.maximolock.app.data.db

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

/** Cache de cadastros versionado (RF02/RF20/RF21). Matrícula sempre texto. */
@Entity(tableName = "catalog_people", indices = [Index("siteId"), Index("matricula")])
data class PersonEntity(
    @PrimaryKey val id: String,
    val siteId: String,
    val name: String,
    val matricula: String?,
    val departmentId: String?,
    val status: String,
    val version: Int,
)

@Entity(tableName = "catalog_tags", indices = [Index("siteId"), Index("tag")])
data class TagEntity(
    @PrimaryKey val id: String,
    val siteId: String,
    val tag: String,
    val level: String?,
    val parentId: String?,
    val description: String,
    val status: String,
    val version: Int,
)

@Entity(tableName = "catalog_departments", indices = [Index("siteId")])
data class DepartmentEntity(
    @PrimaryKey val id: String,
    val siteId: String,
    val code: String,
    val name: String,
    val status: String,
    val version: Int,
)

/** Proposta provisória local: nunca vira cadastro oficial no aparelho (RF03). */
@Entity(tableName = "proposals")
data class ProposalEntity(
    @PrimaryKey val id: String,
    val siteId: String,
    val kind: String,
    val value: String,
    val detailsJson: String,
    val status: String,
    val officialId: String?,
    val synced: Boolean,
)

/** Estado documental e de entrega são independentes (docs/data-model.md). */
@Entity(tableName = "cards", indices = [Index("serial"), Index("tagCode"), Index("syncState")])
data class CardEntity(
    @PrimaryKey val id: String,
    val siteId: String,
    val cardType: String,
    val serial: String,
    val tagCode: String,
    val tagLevel: String?,
    val docState: String,
    val serverVersion: Int,
    val openedAt: String,
    val unlockAt: String?,
    val snapshotJson: String,
    val syncState: String,
    val baixaConfirmada: Boolean,
    val origin: String,
    val updatedAtMillis: Long,
)

@Entity(tableName = "evidences", indices = [Index("cardId"), Index("state")])
data class EvidenceEntity(
    @PrimaryKey val id: String,
    val cardId: String?,
    val phase: String,
    val sha256: String,
    val size: Long,
    val state: String,
    val createdAtMillis: Long,
)

/** Fila durável: o evento só sai daqui após ACK persistido pelo servidor (ADR-003). */
@Entity(tableName = "outbox", indices = [Index("cardId"), Index("state")])
data class OutboxEntity(
    @PrimaryKey val eventId: String,
    val cardId: String,
    val seq: Long,
    val type: String,
    val baseVersion: Int,
    val occurredAt: String,
    val recordedAt: String,
    val payloadJson: String,
    val contentHash: String,
    val grantId: String?,
    val state: String,
    val attempts: Int,
    val lastError: String?,
)

@Entity(tableName = "kv")
data class KvEntity(@PrimaryKey val key: String, val value: String)

object SyncState {
    const val LOCAL_PENDENTE = "LOCAL_PENDENTE"
    const val CONFIRMADO = "CONFIRMADO"
    const val ERRO = "ERRO"
    const val CONFLITO = "CONFLITO"
    const val QUARENTENA = "QUARENTENA"
}

object OutboxState {
    const val PENDENTE = "PENDENTE"
    const val ACK = "ACK"
    const val CONFLITO = "CONFLITO"
    const val REJEITADO = "REJEITADO"
    const val QUARENTENA = "QUARENTENA"
}

object EvidenceState {
    const val LOCAL = "LOCAL"
    const val VALIDADA_SERVIDOR = "VALIDADA_SERVIDOR"
    const val ERRO = "ERRO"
}
