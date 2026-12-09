package br.maximolock.domain

import org.junit.Assert.assertEquals
import org.junit.Test

class AdminPasswordTest {
    private var now = 1_000_000L
    private fun gate() = AdminPassword(AdminPassword.DEFAULT_SHA256) { now }

    @Test
    fun acceptsDefaultPasswordOnly() {
        val g = gate()
        assertEquals(AdminPassword.Result.Ok, g.check("TICONFIG$"))
        assertEquals(AdminPassword.Result.Wrong(4), g.check("ticonfig$"))
        assertEquals(AdminPassword.Result.Wrong(3), g.check("TICONFIG"))
        assertEquals(AdminPassword.Result.Wrong(2), g.check(" TICONFIG$"))
    }

    @Test
    fun locksAfterRepeatedFailuresAndUnlocksLater() {
        val g = gate()
        repeat(AdminPassword.MAX_FAILURES - 1) { g.check("errada") }
        assertEquals(AdminPassword.Result.Locked(60), g.check("errada"))
        assertEquals(AdminPassword.Result.Locked(60), g.check("TICONFIG$"))
        now += AdminPassword.LOCK_MILLIS
        assertEquals(AdminPassword.Result.Ok, g.check("TICONFIG$"))
    }

    @Test
    fun successResetsFailureCount() {
        val g = gate()
        repeat(3) { g.check("errada") }
        g.check("TICONFIG$")
        assertEquals(AdminPassword.Result.Wrong(4), g.check("errada"))
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsMalformedHash() {
        AdminPassword("abc")
    }
}
