package br.maximolock.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import br.maximolock.app.ui.theme.Tokens

/** Página padrão: cabeçalho verde escuro, aviso de demonstração e conteúdo rolável com margem de 16 dp. */
@Composable
fun Page(title: String, onBack: (() -> Unit)? = null, content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxSize().background(Tokens.Background)) {
        Row(Modifier.fillMaxWidth().background(Tokens.PrimaryDark).padding(horizontal = 8.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically) {
            if (onBack != null) {
                OutlinedButton(onClick = onBack, modifier = Modifier.heightIn(min = Tokens.TouchMin)) {
                    Text("Voltar", color = Color.White)
                }
            }
            Text(title, color = Color.White, style = androidx.compose.material3.MaterialTheme.typography.titleLarge,
                modifier = Modifier.padding(start = 12.dp))
        }
        Text("Demonstração — dados fictícios", style = androidx.compose.material3.MaterialTheme.typography.labelSmall,
            color = Tokens.TextSecondary, modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp))
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp), content = content)
    }
}

@Composable
fun PrimaryButton(text: String, enabled: Boolean = true, onClick: () -> Unit) {
    Button(onClick = onClick, enabled = enabled, shape = RoundedCornerShape(8.dp),
        colors = ButtonDefaults.buttonColors(containerColor = Tokens.Primary),
        modifier = Modifier.fillMaxWidth().heightIn(min = Tokens.PrimaryButton)) {
        Text(text, style = androidx.compose.material3.MaterialTheme.typography.labelLarge)
    }
}

@Composable
fun SecondaryButton(text: String, enabled: Boolean = true, onClick: () -> Unit) {
    OutlinedButton(onClick = onClick, enabled = enabled, shape = RoundedCornerShape(8.dp),
        modifier = Modifier.fillMaxWidth().heightIn(min = Tokens.TouchMin)) {
        Text(text, color = Tokens.PrimaryDark, style = androidx.compose.material3.MaterialTheme.typography.labelLarge)
    }
}

enum class Tone(val band: Color, val bg: Color) {
    LOCK(Tokens.LockActive, Tokens.LockActiveBg),
    FORCE(Tokens.ForceActive, Tokens.ForceActiveBg),
    CONFIRMED(Tokens.UnlockConfirmed, Tokens.UnlockConfirmedBg),
    NEUTRAL(Tokens.Border, Tokens.Surface),
    INFO(Tokens.Primary, Tokens.PrimarySoft),
}

/** Cartão com faixa lateral de 4 dp; o estado nunca é transmitido apenas por cor. */
@Composable
fun StateCard(tone: Tone, modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Row(modifier.fillMaxWidth().height(IntrinsicSize.Min).border(1.dp, Tokens.Border, RoundedCornerShape(12.dp))
        .background(tone.bg, RoundedCornerShape(12.dp))) {
        Box(Modifier.width(4.dp).fillMaxHeight().heightIn(min = 48.dp).background(tone.band))
        Column(Modifier.padding(12.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp), content = content)
    }
}

@Composable
fun StatusLabel(text: String, tone: Tone) {
    Text(text, color = tone.band, fontWeight = FontWeight.SemiBold,
        style = androidx.compose.material3.MaterialTheme.typography.labelMedium,
        modifier = Modifier.background(tone.bg, RoundedCornerShape(8.dp)).padding(horizontal = 8.dp, vertical = 2.dp)
            .semantics { contentDescription = "Situação: $text" })
}

@Composable
fun Code(text: String, modifier: Modifier = Modifier) {
    Text(text, modifier = modifier, fontWeight = FontWeight.Bold,
        style = androidx.compose.material3.MaterialTheme.typography.titleMedium.copy(fontFeatureSettings = "tnum"))
}

@Composable
fun Notice(text: String, tone: Tone = Tone.INFO) {
    StateCard(tone) { Text(text, style = androidx.compose.material3.MaterialTheme.typography.bodyMedium) }
}
