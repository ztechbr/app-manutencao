package br.maximolock.domain

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ServerUrlTest {
    private fun ok(input: String, allowHttp: Boolean = false) =
        (ServerUrl.normalize(input, allowHttp) as ServerUrl.Result.Ok).url

    private fun invalid(input: String, allowHttp: Boolean = false) =
        assertTrue(input, ServerUrl.normalize(input, allowHttp) is ServerUrl.Result.Invalid)

    @Test
    fun acceptsHttpsOrigins() {
        assertEquals("https://maximolock.exemplo.invalid", ok("https://MaximoLock.exemplo.invalid/"))
        assertEquals("https://maximolock.exemplo.invalid", ok("  maximolock.exemplo.invalid  "))
        assertEquals("https://api.exemplo.invalid:8443", ok("https://api.exemplo.invalid:8443"))
        assertEquals("https://api.exemplo.invalid", ok("https://api.exemplo.invalid:443"))
        assertEquals("https://api.exemplo.invalid:8443", ok("api.exemplo.invalid:8443"))
    }

    @Test
    fun httpOnlyWhenAllowed() {
        invalid("http://10.0.2.2:8000")
        assertEquals("http://10.0.2.2:8000", ok("http://10.0.2.2:8000", allowHttp = true))
        invalid("ftp://servidor.exemplo.invalid", allowHttp = true)
    }

    @Test
    fun rejectsAmbiguousOrUnsafeForms() {
        invalid("")
        invalid("https://")
        invalid("https:")
        invalid("https://servidor.exemplo.invalid//")
        invalid("https://usuario:senha@servidor.exemplo.invalid")
        invalid("https://servidor.exemplo.invalid/api/v1")
        invalid("https://servidor.exemplo.invalid?x=1")
        invalid("https://servidor.exemplo.invalid#a")
        invalid("https://servidor exemplo.invalid")
        invalid("https://servidor.exemplo.invalid:99999")
    }
}
