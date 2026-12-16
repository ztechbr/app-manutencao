package br.maximolock.app.ui.screens

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.BitmapFactory
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.ImageProxy
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import br.maximolock.app.ui.components.Notice
import br.maximolock.app.ui.components.Page
import br.maximolock.app.ui.components.PrimaryButton
import br.maximolock.app.ui.components.SecondaryButton
import br.maximolock.app.ui.components.Tone

/** M05 — Captura com CameraX; a imagem fica só em memória até ser gravada cifrada no cofre (M06). */
@Composable
fun CameraScreen(onCaptured: (ByteArray) -> Unit, onManual: (() -> Unit)?, onBack: () -> Unit) {
    val context = LocalContext.current
    val owner = LocalLifecycleOwner.current
    var granted by remember {
        mutableStateOf(ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED)
    }
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted = it }
    var error by remember { mutableStateOf<String?>(null) }
    val capture = remember { ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build() }
    LaunchedEffect(Unit) { if (!granted) launcher.launch(Manifest.permission.CAMERA) }

    Page("Fotografar ficha", onBack = onBack) {
        if (!granted) {
            Notice(if (onManual != null) "Permissão de câmera negada. Você pode preencher manualmente."
                else "Permissão de câmera negada.", Tone.FORCE)
            SecondaryButton("Permitir câmera") { launcher.launch(Manifest.permission.CAMERA) }
        } else {
            Text("Enquadre a ficha inteira, sem reflexo.", style = MaterialTheme.typography.bodyLarge)
            AndroidView(modifier = Modifier.fillMaxWidth().height(360.dp), factory = { ctx ->
                PreviewView(ctx).also { view ->
                    val future = ProcessCameraProvider.getInstance(ctx)
                    future.addListener({
                        val provider = future.get()
                        val preview = Preview.Builder().build().also { it.surfaceProvider = view.surfaceProvider }
                        runCatching {
                            provider.unbindAll()
                            provider.bindToLifecycle(owner, CameraSelector.DEFAULT_BACK_CAMERA, preview, capture)
                        }.onFailure { error = "Câmera indisponível neste aparelho." }
                    }, ContextCompat.getMainExecutor(ctx))
                }
            })
            error?.let { Notice(it, Tone.LOCK) }
            PrimaryButton("Capturar") {
                capture.takePicture(ContextCompat.getMainExecutor(context), object : ImageCapture.OnImageCapturedCallback() {
                    override fun onCaptureSuccess(image: ImageProxy) {
                        val buffer = image.planes[0].buffer
                        val bytes = ByteArray(buffer.remaining()).also { buffer.get(it) }
                        image.close()
                        onCaptured(bytes)
                    }

                    override fun onError(exception: ImageCaptureException) {
                        error = if (onManual != null) "Falha na captura. Tente novamente ou preencha manualmente."
                            else "Falha na captura. Tente novamente."
                    }
                })
            }
        }
        onManual?.let { SecondaryButton("Preencher manualmente", onClick = it) }
    }
}

/** M06 — Conferência da imagem antes da leitura. */
@Composable
fun ImageReviewScreen(bytes: ByteArray?, onUse: () -> Unit, onRetake: () -> Unit, onBack: () -> Unit) {
    val bitmap = remember(bytes) { bytes?.let { BitmapFactory.decodeByteArray(it, 0, it.size)?.asImageBitmap() } }
    Page("Conferir foto", onBack = onBack) {
        if (bitmap != null) Image(bitmap, contentDescription = "Foto capturada da ficha", modifier = Modifier.fillMaxWidth().height(360.dp))
        else Notice("Imagem indisponível.", Tone.FORCE)
        Text("A ficha está legível e inteira?", style = MaterialTheme.typography.bodyLarge)
        PrimaryButton("Usar foto", enabled = bitmap != null, onClick = onUse)
        SecondaryButton("Tirar outra", onClick = onRetake)
    }
}
