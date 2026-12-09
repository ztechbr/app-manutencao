package br.maximolock.app.data.repo

import android.content.Context
import br.maximolock.app.BuildConfig
import br.maximolock.domain.AdminPassword
import br.maximolock.domain.ServerUrl

/**
 * Servidor remoto escolhido no aparelho (ADR-008). Sem escolha, vale o endereço do build. No piloto o valor
 * deve vir do MDM (configuração gerenciada); a tela de servidor é para demonstração e implantação assistida.
 * O endereço não é segredo e fica em preferências privadas do app (backup desabilitado).
 */
class ServerConfig(context: Context) {
    private val prefs = context.getSharedPreferences("server", Context.MODE_PRIVATE)

    val buildDefault: String = BuildConfig.API_BASE_URL

    /** Senha da TI exigida antes de abrir a tela "Servidor" (ADR-010). Contador de erros só em memória. */
    val adminPassword = AdminPassword(BuildConfig.SERVER_CONFIG_SHA256)

    fun baseUrl(): String = prefs.getString(KEY, null) ?: buildDefault

    fun isCustom(): Boolean = prefs.contains(KEY)

    fun normalize(input: String): ServerUrl.Result = ServerUrl.normalize(input, allowHttp = BuildConfig.DEBUG)

    fun save(url: String) {
        if (url == buildDefault) prefs.edit().remove(KEY).commit() else prefs.edit().putString(KEY, url).commit()
    }

    private companion object { const val KEY = "baseUrl" }
}
