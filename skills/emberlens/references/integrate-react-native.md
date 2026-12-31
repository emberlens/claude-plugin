# Add the model to a React Native app

This builds on the app-ready kit. The kit is Premium ($19.99 one time) and needs the next app update: it is not in the App Store yet (see SKILL.md). The kit has no React Native code. It has Swift and Kotlin code. You wrap that code in a native module, then call the module from one screen. Do not write your own model code.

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

Read `README.md` and `test-report.md` in the kit. The README is the source of truth for the Swift and Kotlin parts. Open `model.json`: `"kind"` says `classifier` or `detector`.

## Add the kit files

1. ONNX Runtime Mobile on both sides.
   - iOS: add `pod 'onnxruntime-objc'` to the Podfile in the `ios` folder and run `pod install`.
   - Android: add `implementation("com.microsoft.onnxruntime:onnxruntime-android:<newest version>")` to `android/app/build.gradle`.
2. Put `model.onnx` and `model.json` on both sides (a classifier kit also has `finder.onnx`):
   - iOS: add them to the app target in Xcode (Copy Bundle Resources).
   - Android: put them in `android/app/src/main/assets/`.
3. iOS: add `ios/EmberlensModel.swift` to the app target. Add the native module below next to it.
4. Android: add `android/EmberlensModel.kt` to the app module (package `com.emberlens.kit`). Add the native module below in the same package.
5. Keep the licence files (`FINDER_LICENSE.txt`, and `MODEL_LICENSE.txt` if there is one) with the model, and ship them with the app.

## The kit's calls

The Swift and Kotlin class is `EmberlensModel`. Use the call that fits `model.json`:

- Classifier, whole photo or one box: `model.classify(image, box)` returns `Prediction` items (`name`, `score`; best first).
- Classifier, no boxes yet: `model.findAndName(image)` returns `FoundBox` items: `box`, `topClass`, `score` and `name`. The name is nil (null) when the top class is "other" or the score is under 0.6.
- Detector: `model.detect(image)` returns `Detection` items (`name`, `score`, `box`).

On iOS the image is an upright `CGImage`. On Android it is a `Bitmap`. A box is 0 to 1 of the photo, origin top left. The module below wraps `findAndName`. For a detector, wrap `detect` the same way.

## The native module

### iOS (Swift)

The app needs a bridging header with `#import <React/RCTBridgeModule.h>`. Two files:

`EmberlensKit.m`

```objc
#import <React/RCTBridgeModule.h>

@interface RCT_EXTERN_MODULE(EmberlensKit, NSObject)
RCT_EXTERN_METHOD(findAndName:(NSString *)path
                  resolver:(RCTPromiseResolveBlock)resolve
                  rejecter:(RCTPromiseRejectBlock)reject)
@end
```

`EmberlensKit.swift`

```swift
import Foundation
import UIKit

@objc(EmberlensKit)
final class EmberlensKit: NSObject {
    private var loaded: EmberlensModel?
    private let lock = NSLock()

    @objc static func requiresMainQueueSetup() -> Bool { false }

    // Called from background threads: the lock keeps it to one model.
    private func loadModel() throws -> EmberlensModel {
        lock.lock()
        defer { lock.unlock() }
        if let loaded { return loaded }
        let made = try EmberlensModel(
            modelURL: Bundle.main.url(forResource: "model", withExtension: "onnx")!,
            configURL: Bundle.main.url(forResource: "model", withExtension: "json")!)
        loaded = made
        return made
    }

    // path: a file path of the photo (not a content URI).
    @objc(findAndName:resolver:rejecter:)
    func findAndName(_ path: String, resolve: @escaping RCTPromiseResolveBlock,
                     reject: @escaping RCTPromiseRejectBlock) {
        DispatchQueue.global(qos: .userInitiated).async {
            do {
                guard let picked = UIImage(contentsOfFile: path) else {
                    reject("emberlens", "Could not read that photo.", nil)
                    return
                }
                // An upright CGImage: draw the UIImage into a new image first.
                let upright = UIGraphicsImageRenderer(size: picked.size).image { _ in
                    picked.draw(at: .zero)
                }
                guard let cgImage = upright.cgImage else {
                    reject("emberlens", "Could not read that photo.", nil)
                    return
                }
                let model = try self.loadModel()
                let found = try model.findAndName(cgImage).map { box -> [String: Any] in
                    [
                        "name": box.name.map { $0 as Any } ?? NSNull(),
                        "topClass": box.topClass,
                        "score": box.score,
                        "box": [box.box.minX, box.box.minY, box.box.width, box.box.height],
                    ]
                }
                resolve(found)
            } catch {
                reject("emberlens", error.localizedDescription, error)
            }
        }
    }
}
```

### Android (Kotlin)

`EmberlensKitModule.kt`

```kotlin
package com.emberlens.kit

import android.graphics.BitmapFactory
import com.facebook.react.bridge.Arguments
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod

class EmberlensKitModule(private val reactContext: ReactApplicationContext) :
    ReactContextBaseJavaModule(reactContext) {

    private var loaded: EmberlensModel? = null

    override fun getName() = "EmberlensKit"

    @Synchronized
    private fun loadModel(): EmberlensModel =
        loaded ?: EmberlensModel(reactContext).also { loaded = it }

    // path: a file path of the photo (not a content URI).
    @ReactMethod
    fun findAndName(path: String, promise: Promise) {
        Thread {
            try {
                val bitmap = BitmapFactory.decodeFile(path)
                    ?: return@Thread promise.reject("emberlens", "Could not read that photo.")
                val model = loadModel()
                val out = Arguments.createArray()
                for (f in model.findAndName(bitmap)) {
                    val row = Arguments.createMap()
                    if (f.name == null) row.putNull("name") else row.putString("name", f.name)
                    row.putString("topClass", f.topClass)
                    row.putDouble("score", f.score.toDouble())
                    val box = Arguments.createArray()
                    box.pushDouble(f.box.left.toDouble())
                    box.pushDouble(f.box.top.toDouble())
                    box.pushDouble(f.box.width().toDouble())
                    box.pushDouble(f.box.height().toDouble())
                    row.putArray("box", box)
                    out.pushMap(row)
                }
                promise.resolve(out)
            } catch (e: Exception) {
                promise.reject("emberlens", e.message ?: "The model could not run.", e)
            }
        }.start()
    }

    override fun invalidate() {
        loaded?.close()
        loaded = null
        super.invalidate()
    }
}
```

Add a `ReactPackage` that returns `EmberlensKitModule`, and add it to `getPackages()` in `MainApplication`. `BitmapFactory.decodeFile` does not turn a rotated photo upright. If photos come out sideways, rotate the bitmap by its EXIF orientation first.

## One screen

The JavaScript side calls the module. This screen uses `react-native-image-picker`; use any picker you already have.

```tsx
import React, { useState } from 'react';
import { Button, NativeModules, Text, View } from 'react-native';
import { launchImageLibrary } from 'react-native-image-picker';

type Found = { name: string | null; topClass: string; score: number; box: number[] };

export function EmberlensScreen() {
  const [message, setMessage] = useState('Pick a photo.');
  const [lines, setLines] = useState<string[]>([]);

  const pick = async () => {
    const result = await launchImageLibrary({ mediaType: 'photo' });
    const uri = result.assets?.[0]?.uri;
    if (!uri) return;
    setMessage('Working...');
    try {
      const path = decodeURIComponent(uri.replace('file://', ''));
      const found: Found[] = await NativeModules.EmberlensKit.findAndName(path);
      setLines(found.map((f) => `${f.name ?? 'unknown'}  ${Math.round(f.score * 100)}%`));
      setMessage(found.length === 0 ? 'Nothing found.' : `Found ${found.length}.`);
    } catch (e: any) {
      setMessage(e?.message ?? 'The model could not run.');
    }
  };

  return (
    <View style={{ padding: 16 }}>
      <Button title="Pick a photo" onPress={pick} />
      <Text>{message}</Text>
      {lines.map((line) => (
        <Text key={line}>{line}</Text>
      ))}
    </View>
  );
}
```

For one answer from many photos or items (a count, a share, or "is one broken?"), read `many-photos.md`.

## Check it

Run the screen on a few photos you know. Compare with `test-report.md`. If the answers look wrong, check that `model.onnx` and `model.json` come from the same kit.
