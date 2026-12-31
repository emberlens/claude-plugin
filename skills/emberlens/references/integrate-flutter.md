# Add the model to a Flutter app

This builds on the app-ready kit. The kit is Premium ($19.99 one time) and needs the next app update: it is not in the App Store yet (see SKILL.md). The kit holds a tested model and ready code: a Dart file, and Swift and Kotlin files that join it to the iOS and Android code with a platform channel. You add them to the app, then call the Dart file from one widget. Do not write your own model code.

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

Read `README.md` and `test-report.md` in the kit. The README is the source of truth, and its Flutter section has the exact lines for `AppDelegate.swift` and `MainActivity.kt`. Open `model.json`: `"kind"` says `classifier` or `detector`.

## Add the kit files

1. ONNX Runtime Mobile on both sides. You add no Dart package.
   - iOS: add `pod 'onnxruntime-objc'` to the Podfile in the `ios` folder and run `pod install`.
   - Android: add `implementation("com.microsoft.onnxruntime:onnxruntime-android:<newest version>")` to the dependencies of `android/app`.
2. Put `model.onnx` and `model.json` on both native sides (a classifier kit also has `finder.onnx`):
   - iOS: add them to the Runner target in Xcode (Copy Bundle Resources).
   - Android: put them in `android/app/src/main/assets/`.
3. Add `flutter/emberlens_model.dart` to the `lib` folder.
4. iOS: add `flutter/ios/EmberlensModelChannel.swift` and `ios/EmberlensModel.swift` to the Runner target. Register the channel: call `EmberlensModelChannel.register(with:)` once in `AppDelegate.swift` (the README shows the line for new and old Flutter projects).
5. Android: add `flutter/android/EmberlensModelChannel.kt` and `android/EmberlensModel.kt` to the app module. Call `EmberlensModelChannel.register(...)` once in `MainActivity.kt` (the README shows it).
6. Keep the licence files (`FINDER_LICENSE.txt`, and `MODEL_LICENSE.txt` if there is one) with the model, and ship them with the app.

## The kit's calls

The Dart class is `EmberlensModel`. All its functions are static and return a `Future`. They take the photo as `Uint8List` (a JPEG or PNG file).

- Classifier, whole photo or one box: `EmberlensModel.classify(bytes, box: rect)` returns `List<Prediction>` (`name`, `score`; best first). `box` is a `Rect`, 0 to 1 of the photo, origin top left.
- Classifier, no boxes yet: `EmberlensModel.findAndName(bytes)` returns `List<FoundBox>`. The finder finds the objects. The model names each one. A `FoundBox` has `box`, `topClass`, `score` and `name`. The name is null when the top class is "other" or the score is under 0.6. Skip those, or show them as unknown.
- Detector: `EmberlensModel.detect(bytes)` returns `List<Detection>` (`name`, `score`, `box`).

A failure comes as a `PlatformException` with a message.

## One widget

This widget picks a photo, runs the kit and lists what it finds. It is for a classifier kit. For a detector, call `detect` and show `name` and `score`. It uses the `image_picker` package; use any picker you already have.

```dart
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:image_picker/image_picker.dart';

import 'emberlens_model.dart';

class EmberlensScreen extends StatefulWidget {
  const EmberlensScreen({super.key});

  @override
  State<EmberlensScreen> createState() => _EmberlensScreenState();
}

class _EmberlensScreenState extends State<EmberlensScreen> {
  String _message = 'Pick a photo.';
  List<String> _lines = const [];

  Future<void> _pick() async {
    final XFile? file = await ImagePicker().pickImage(source: ImageSource.gallery);
    if (file == null) return;
    setState(() => _message = 'Working...');
    try {
      final Uint8List bytes = await file.readAsBytes();
      final List<FoundBox> found = await EmberlensModel.findAndName(bytes);
      setState(() {
        _lines = [
          for (final FoundBox f in found)
            '${f.name ?? 'unknown'}  ${(f.score * 100).round()}%',
        ];
        _message = found.isEmpty ? 'Nothing found.' : 'Found ${found.length}.';
      });
    } on PlatformException catch (e) {
      setState(() => _message = e.message ?? 'The model could not run.');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Emberlens')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            FilledButton(onPressed: _pick, child: const Text('Pick a photo')),
            const SizedBox(height: 12),
            Text(_message),
            for (final String line in _lines) Text(line),
          ],
        ),
      ),
    );
  }
}
```

For one answer from many photos or items (a count, a share, or "is one broken?"), read `many-photos.md`.

## Check it

Run the widget on a few photos you know. Compare with `test-report.md`. If the answers look wrong, check that `model.onnx` and `model.json` come from the same kit.
