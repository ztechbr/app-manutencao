package br.maximolock.app.security

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.io.File
import java.security.KeyStore
import java.security.SecureRandom
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * Chaves no Android Keystore, nunca embutidas no código (RNF12). A frase do SQLCipher é aleatória por
 * instalação e fica cifrada no diretório no_backup; as fotos usam chave AES-GCM própria do Keystore.
 */
class KeyManager(private val context: Context) {
    private val keyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }

    fun key(alias: String): SecretKey {
        (keyStore.getKey(alias, null) as? SecretKey)?.let { return it }
        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        generator.init(
            KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setKeySize(256)
                .build(),
        )
        return generator.generateKey()
    }

    fun encrypt(alias: String, plain: ByteArray, aad: ByteArray? = null): ByteArray {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, key(alias))
        aad?.let { cipher.updateAAD(it) }
        val body = cipher.doFinal(plain)
        return byteArrayOf(cipher.iv.size.toByte()) + cipher.iv + body
    }

    fun decrypt(alias: String, blob: ByteArray, aad: ByteArray? = null): ByteArray {
        val ivLen = blob[0].toInt()
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, key(alias), GCMParameterSpec(128, blob, 1, ivLen))
        aad?.let { cipher.updateAAD(it) }
        return cipher.doFinal(blob, 1 + ivLen, blob.size - 1 - ivLen)
    }

    fun databasePassphrase(): ByteArray {
        val file = File(context.noBackupFilesDir, "db.key")
        if (file.exists()) return decrypt(DB_ALIAS, file.readBytes())
        val secret = ByteArray(32).also { SecureRandom().nextBytes(it) }
        val tmp = File(file.path + ".tmp")
        tmp.writeBytes(encrypt(DB_ALIAS, secret))
        check(tmp.renameTo(file)) { "falha ao gravar chave do banco" }
        return secret
    }

    companion object {
        const val DB_ALIAS = "maximolock-db"
        const val EVIDENCE_ALIAS = "maximolock-evidence"
    }
}
