package br.maximolock.app.data.db

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import br.maximolock.app.security.KeyManager
import net.zetetic.database.sqlcipher.SupportOpenHelperFactory

@Database(
    entities = [PersonEntity::class, TagEntity::class, DepartmentEntity::class, ProposalEntity::class,
        CardEntity::class, EvidenceEntity::class, OutboxEntity::class, KvEntity::class],
    version = 1,
    exportSchema = true,
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun catalog(): CatalogDao
    abstract fun cards(): CardDao
    abstract fun outbox(): OutboxDao
    abstract fun kv(): KvDao

    companion object {
        /** SQLCipher com frase aleatória protegida pelo Android Keystore (ADR-002). Migrations nunca destrutivas. */
        fun open(context: Context, keys: KeyManager): AppDatabase {
            System.loadLibrary("sqlcipher")
            val factory = SupportOpenHelperFactory(keys.databasePassphrase())
            return Room.databaseBuilder(context, AppDatabase::class.java, "maximolock.db")
                .openHelperFactory(factory)
                .setJournalMode(JournalMode.WRITE_AHEAD_LOGGING)
                .build()
        }
    }
}
