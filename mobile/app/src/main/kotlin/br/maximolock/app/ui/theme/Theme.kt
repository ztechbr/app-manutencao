package br.maximolock.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Tokens do sistema visual Stitch (docs/stitch/maximo_lock_design_system.md). */
object Tokens {
    val Primary = Color(0xFF237A50)
    val PrimaryDark = Color(0xFF164C37)
    val PrimarySoft = Color(0xFFDCEEE3)
    val Background = Color(0xFFF4F7F5)
    val Surface = Color(0xFFFFFFFF)
    val SurfaceSubtle = Color(0xFFEDF3EF)
    val OnSurface = Color(0xFF172D24)
    val TextSecondary = Color(0xFF52665B)
    val Border = Color(0xFFCBD8D0)
    val LockActive = Color(0xFFB42318)
    val LockActiveBg = Color(0xFFFDE9E7)
    val ForceActive = Color(0xFF995600)
    val ForceActiveBg = Color(0xFFFFF1D6)
    val UnlockConfirmed = Color(0xFF52616B)
    val UnlockConfirmedBg = Color(0xFFEDF0F2)
    val Focus = Color(0xFF1D4ED8)
    val TouchMin = 48.dp
    val PrimaryButton = 56.dp
}

private val typography = Typography(
    headlineMedium = TextStyle(fontSize = 24.sp, fontWeight = FontWeight.Bold, lineHeight = 32.sp),
    titleLarge = TextStyle(fontSize = 20.sp, fontWeight = FontWeight.SemiBold, lineHeight = 28.sp),
    titleMedium = TextStyle(fontSize = 16.sp, fontWeight = FontWeight.SemiBold, lineHeight = 24.sp),
    bodyLarge = TextStyle(fontSize = 16.sp, lineHeight = 24.sp),
    bodyMedium = TextStyle(fontSize = 14.sp, lineHeight = 20.sp),
    labelLarge = TextStyle(fontSize = 16.sp, fontWeight = FontWeight.SemiBold, lineHeight = 20.sp),
    labelMedium = TextStyle(fontSize = 14.sp, fontWeight = FontWeight.SemiBold, lineHeight = 20.sp),
    labelSmall = TextStyle(fontSize = 12.sp, fontWeight = FontWeight.SemiBold, lineHeight = 16.sp),
)

@Composable
fun MaximoLockTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = lightColorScheme(
            primary = Tokens.Primary, onPrimary = Color.White, primaryContainer = Tokens.PrimarySoft,
            onPrimaryContainer = Tokens.PrimaryDark, background = Tokens.Background, onBackground = Tokens.OnSurface,
            surface = Tokens.Surface, onSurface = Tokens.OnSurface, surfaceVariant = Tokens.SurfaceSubtle,
            onSurfaceVariant = Tokens.TextSecondary, outline = Tokens.Border, error = Tokens.LockActive,
        ),
        typography = typography,
        content = content,
    )
}
