# Add the model to an iOS app (SwiftUI)

This builds on the app-ready kit. The kit is Premium ($19.99 one time) and needs the next app update: it is not in the App Store yet (see SKILL.md). The kit holds a tested model and ready Swift code. You add it to the app, then call it from one screen. Do not write your own model code.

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

The model may have been trained on the phone, in the Test step. That is fine. It is a plain .onnx file, and the kit works the same way.

Read `README.md` and `test-report.md` in the kit. The README is the source of truth for the kit. Open `model.json`: `"kind"` says `classifier` or `detector`.

## Add the kit files

1. ONNX Runtime Mobile: add `pod 'onnxruntime-objc'` to the Podfile and run `pod install`. Use the newest version. It is MIT licensed.
2. Add `model.onnx` and `model.json` to the app target (Copy Bundle Resources). A classifier kit also has `finder.onnx`: add it too.
3. Add `ios/EmberlensModel.swift` to the project.
4. Keep the licence files (`FINDER_LICENSE.txt`, and `MODEL_LICENSE.txt` if there is one) with the model, and ship them with the app.

The kit has no class names in code. To change the classes, change `model.onnx` and `model.json` together.

## The kit's calls

The Swift class is `EmberlensModel`. Create it once:

```swift
let model = try EmberlensModel(
    modelURL: Bundle.main.url(forResource: "model", withExtension: "onnx")!,
    configURL: Bundle.main.url(forResource: "model", withExtension: "json")!)
```

Then call one of these. They take an upright `CGImage`.

- Classifier, whole photo or one box: `model.classify(cgImage, box: rect)` returns `[Prediction]` (`name`, `score`; best first). `box` is a `CGRect`, 0 to 1 of the photo, origin top left. Leave `box` out to name the whole photo.
- Classifier, no boxes yet: `model.findAndName(cgImage)` returns `[FoundBox]`. The finder finds the objects. The model names each one. A `FoundBox` has `box`, `topClass`, `score` and `name`. The name is nil when the top class is "other" or the score is under 0.6. Skip those, or show them as unknown.
- Detector: `model.detect(cgImage)` returns `[Detection]` (`name`, `score`, `box`).

Run the model off the main thread.

## One screen

This SwiftUI screen picks a photo, runs the kit and lists what it finds. It is for a classifier kit. For a detector, call `detect` and show `name` and `score`.

```swift
import PhotosUI
import SwiftUI

struct EmberlensScreen: View {
    @State private var pick: PhotosPickerItem?
    @State private var lines: [String] = []
    @State private var message = "Pick a photo."

    var body: some View {
        VStack(spacing: 16) {
            PhotosPicker("Pick a photo", selection: $pick, matching: .images)
            Text(message).foregroundStyle(.secondary)
            List(lines, id: \.self) { Text($0) }
        }
        .padding()
        .task(id: pick) {
            guard let item = pick else { return }
            await run(item)
        }
    }

    private func run(_ item: PhotosPickerItem) async {
        message = "Working..."
        do {
            guard let data = try await item.loadTransferable(type: Data.self) else {
                message = "Could not read that photo."
                return
            }
            // Data can cross to another thread. The image is made there.
            let found = try await Task.detached(priority: .userInitiated) {
                try Self.findNames(in: data)
            }.value
            lines = found
            message = found.isEmpty ? "Nothing found." : "Found \(found.count)."
        } catch {
            message = error.localizedDescription
        }
    }

    private nonisolated static func findNames(in data: Data) throws -> [String] {
        guard let picked = UIImage(data: data) else { return [] }
        // An upright CGImage at scale 1: draw the UIImage into a new image first.
        let format = UIGraphicsImageRendererFormat()
        format.scale = 1
        let upright = UIGraphicsImageRenderer(size: picked.size, format: format).image { _ in
            picked.draw(at: .zero)
        }
        guard let cgImage = upright.cgImage else { return [] }
        let model = try EmberlensModel(
            modelURL: Bundle.main.url(forResource: "model", withExtension: "onnx")!,
            configURL: Bundle.main.url(forResource: "model", withExtension: "json")!)
        return try model.findAndName(cgImage).map { box in
            "\(box.name ?? "unknown")  \(Int(box.score * 100))%"
        }
    }
}
```

In a real app, create the model once and keep it. Loading it for each photo is slow.

For one answer from many photos or items (a count, a share, or "is one broken?"), read `many-photos.md`.

## Check it

Run the screen on a few photos you know. Compare with `test-report.md`. If the answers look wrong, check that `model.onnx` and `model.json` come from the same kit.
