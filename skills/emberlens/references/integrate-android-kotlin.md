# Add the model to an Android app (Jetpack Compose)

This builds on the app-ready kit. The kit is Premium ($19.99 one time) and needs the next app update: it is not in the App Store yet (see SKILL.md). The kit holds a tested model and ready Kotlin code. You add it to the app, then call it from one screen. Do not write your own model code.

## Before the kit exists

Today the user can test the model on their own photos:

1. Send the .onnx file to the iPhone, for example with AirDrop.
2. In Emberlens, open the Test step. The sheet is called "Test your model".
3. Tap Add model and pick the .onnx file. This is a Premium feature.
4. Check the results on the photos.

Say the kit comes with the next app update. Do not write kit code by hand.

## Get the kit

1. Send the .onnx file to the iPhone, for example with AirDrop.
2. In Emberlens, open the Test step and tap Add model. Pick the .onnx file.
3. Check the results on your photos. Do this before you ship.
4. Tap "Export app-ready kit". This is Premium ($19.99 one time).
5. Give the kit folder (or zip) to Claude.

The model may have been trained on the phone. That is fine. It is a plain .onnx file, and the kit works the same way.

Read `README.md` and `test-report.md` in the kit. The README is the source of truth for the kit. Open `model.json`: `"kind"` says `classifier` or `detector`.

## Add the kit files

1. ONNX Runtime Mobile: add `implementation("com.microsoft.onnxruntime:onnxruntime-android:<newest version>")` to the dependencies of the app module. It is MIT licensed.
2. Put `model.onnx` and `model.json` in `app/src/main/assets/`. A classifier kit also has `finder.onnx`: put it there too.
3. Add `android/EmberlensModel.kt` to the app module. Its package is `com.emberlens.kit`.
4. Keep the licence files (`FINDER_LICENSE.txt`, and `MODEL_LICENSE.txt` if there is one) with the model, and ship them with the app.

## The kit's calls

The Kotlin class is `EmberlensModel`. Create it with a `Context`: `EmberlensModel(context)`. It reads `model.onnx` and `model.json` from the assets folder. It is `AutoCloseable`: call `model.close()` when you are done.

- Classifier, whole photo or one box: `model.classify(bitmap, box)` returns `List<Prediction>` (`name`, `score`; best first). `box` is a `RectF`, 0 to 1 of the photo, origin top left. Leave `box` out to name the whole photo.
- Classifier, no boxes yet: `model.findAndName(bitmap)` returns `List<FoundBox>`. The finder finds the objects. The model names each one. A `FoundBox` has `box`, `topClass`, `score` and `name`. The name is null when the top class is "other" or the score is under 0.6. Skip those, or show them as unknown.
- Detector: `model.detect(bitmap)` returns `List<Detection>` (`name`, `score`, `box`).

Run the model off the main thread.

## One screen

This Compose screen picks a photo, runs the kit and lists what it finds. It is for a classifier kit. For a detector, call `detect` and show `name` and `score`. It needs Android 9 (API 28) or newer for the photo decode.

```kotlin
import android.graphics.Bitmap
import android.graphics.ImageDecoder
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.emberlens.kit.EmberlensModel
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
fun EmberlensScreen() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var message by remember { mutableStateOf("Pick a photo.") }
    var lines by remember { mutableStateOf(listOf<String>()) }
    // Load the model off the main thread, once. Close it when the screen leaves.
    val loaded = produceState<EmberlensModel?>(initialValue = null) {
        value = withContext(Dispatchers.Default) { EmberlensModel(context) }
        awaitDispose { value?.close() }
    }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        val model = loaded.value
        if (model == null) {
            message = "The model is still loading."
            return@rememberLauncherForActivityResult
        }
        message = "Working..."
        scope.launch {
            try {
                val found = withContext(Dispatchers.Default) {
                    val source = ImageDecoder.createSource(context.contentResolver, uri)
                    val bitmap = ImageDecoder.decodeBitmap(source) { decoder, _, _ ->
                        decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
                    }.copy(Bitmap.Config.ARGB_8888, false)
                    model.findAndName(bitmap).map { "${it.name ?: "unknown"}  ${(it.score * 100).toInt()}%" }
                }
                lines = found
                message = if (found.isEmpty()) "Nothing found." else "Found ${found.size}."
            } catch (e: Exception) {
                message = e.message ?: "The model could not run."
            }
        }
    }

    Column(Modifier.padding(16.dp)) {
        Button(onClick = {
            picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
        }) { Text("Pick a photo") }
        Text(message)
        lines.forEach { Text(it) }
    }
}
```

For one answer from many photos or items (a count, a share, or "is one broken?"), read `many-photos.md`.

## Check it

Run the screen on a few photos you know. Compare with `test-report.md`. If the answers look wrong, check that `model.onnx` and `model.json` come from the same kit.
