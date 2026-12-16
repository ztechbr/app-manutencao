package br.maximolock.app.data.db

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface CatalogDao {
    @Upsert suspend fun upsertPeople(items: List<PersonEntity>)
    @Upsert suspend fun upsertTags(items: List<TagEntity>)
    @Upsert suspend fun upsertDepartments(items: List<DepartmentEntity>)
    @Upsert suspend fun upsertProposals(items: List<ProposalEntity>)

    @Query("SELECT * FROM catalog_people WHERE siteId = :site AND status != 'INATIVO'")
    suspend fun people(site: String): List<PersonEntity>

    @Query("SELECT * FROM catalog_tags WHERE siteId = :site AND status != 'INATIVO'")
    suspend fun tags(site: String): List<TagEntity>

    @Query("SELECT * FROM catalog_departments WHERE siteId = :site AND status != 'INATIVO'")
    suspend fun departments(site: String): List<DepartmentEntity>

    @Query("SELECT * FROM proposals WHERE synced = 0")
    suspend fun unsyncedProposals(): List<ProposalEntity>

    @Query("UPDATE proposals SET synced = 1 WHERE id = :id")
    suspend fun markProposalSynced(id: String)

    @Query("SELECT COUNT(*) FROM catalog_tags")
    suspend fun tagCount(): Int
}

@Dao
interface CardDao {
    @Insert(onConflict = OnConflictStrategy.ABORT) suspend fun insertCard(card: CardEntity)
    @Upsert suspend fun upsertCard(card: CardEntity)
    @Upsert suspend fun upsertEvidence(evidence: EvidenceEntity)

    @Query("SELECT * FROM cards ORDER BY openedAt DESC")
    fun observeCards(): Flow<List<CardEntity>>

    @Query("SELECT * FROM cards WHERE id = :id")
    suspend fun card(id: String): CardEntity?

    @Query("SELECT * FROM cards WHERE id = :id")
    fun observeCard(id: String): Flow<CardEntity?>

    @Query("SELECT * FROM cards WHERE serial = :q OR tagCode LIKE :prefix || '%' ORDER BY openedAt DESC LIMIT 50")
    suspend fun search(q: String, prefix: String): List<CardEntity>

    @Query("SELECT * FROM cards WHERE docState = 'ABERTURA_REGISTRADA' ORDER BY openedAt DESC")
    suspend fun openCards(): List<CardEntity>

    @Query("SELECT * FROM evidences WHERE id = :id")
    suspend fun evidence(id: String): EvidenceEntity?

    @Query("SELECT * FROM evidences WHERE cardId = :cardId")
    suspend fun evidences(cardId: String): List<EvidenceEntity>

    @Query("SELECT * FROM evidences WHERE state = 'LOCAL' AND cardId IS NOT NULL")
    suspend fun evidencesToUpload(): List<EvidenceEntity>

    @Query("UPDATE evidences SET state = :state WHERE id = :id")
    suspend fun setEvidenceState(id: String, state: String)

    @Query("UPDATE cards SET syncState = :state, updatedAtMillis = :now WHERE id = :id")
    suspend fun setSyncState(id: String, state: String, now: Long)

    @Query("UPDATE cards SET serverVersion = :version, syncState = :state, updatedAtMillis = :now WHERE id = :id")
    suspend fun ackCard(id: String, version: Int, state: String, now: Long)

    @Query("UPDATE cards SET baixaConfirmada = :confirmed WHERE id = :id")
    suspend fun setBaixa(id: String, confirmed: Boolean)
}

@Dao
interface OutboxDao {
    @Insert(onConflict = OnConflictStrategy.ABORT) suspend fun insertOutbox(item: OutboxEntity)

    @Query("SELECT * FROM outbox WHERE state = 'PENDENTE' ORDER BY seq LIMIT :limit")
    suspend fun pending(limit: Int): List<OutboxEntity>

    @Query("SELECT * FROM outbox ORDER BY seq DESC")
    fun observeAll(): Flow<List<OutboxEntity>>

    @Query("SELECT COUNT(*) FROM outbox WHERE state = 'PENDENTE'")
    fun observePendingCount(): Flow<Int>

    @Query("SELECT COUNT(*) FROM evidences WHERE state = 'LOCAL' AND cardId IS NOT NULL")
    fun observePendingPhotos(): Flow<Int>

    @Query("UPDATE outbox SET state = :state, lastError = :error, attempts = attempts + 1 WHERE eventId = :id")
    suspend fun setState(id: String, state: String, error: String?)

    @Query("SELECT COALESCE(MAX(seq), 0) FROM outbox")
    suspend fun maxSeq(): Long

    @Query("SELECT COUNT(*) FROM outbox WHERE cardId = :cardId AND state IN ('PENDENTE','CONFLITO','REJEITADO','QUARENTENA')")
    suspend fun openForCard(cardId: String): Int
}

@Dao
interface KvDao {
    @Upsert suspend fun put(item: KvEntity)
    @Query("SELECT value FROM kv WHERE `key` = :key") suspend fun get(key: String): String?
    @Query("SELECT value FROM kv WHERE `key` = :key") fun observe(key: String): Flow<String?>
    @Query("DELETE FROM kv WHERE `key` = :key") suspend fun delete(key: String)
}
