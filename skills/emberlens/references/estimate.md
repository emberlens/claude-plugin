# How fast and how big is the model on a phone

Use this when the user asks how fast a model runs on a phone, how much memory it takes, or how big the file is.

Say only what the table says. A cell that says "not measured yet" has no number. Do not guess one, and do not take one from another model or another phone.

## What the SDK makes

| Model | Input size | File size | Speed on a phone | Memory on a phone |
|---|---|---|---|---|
| Classifier from the SDK (`make-model --kind classify`): ResNet-18, names the object in a box | 224 x 224 | about 44.7 MB | not measured yet | not measured yet |
| Detector from the SDK (`make-model --kind detect`): Faster R-CNN with MobileNetV3-Large 320 FPN, finds objects in a photo | 320 x 320 | not measured yet | not measured yet | not measured yet |
| Classifier trained on the phone (Test step; MobileNetV3-Small features and a trained last layer) | 224 x 224 | not measured yet | not measured yet | not measured yet |

Where the numbers come from:

- Input sizes: the SDK. `size=224` for classifiers in `sdk/python/emberlens/train.py`; `DETECTOR_SIZE = 320` in `sdk/python/emberlens/torch_data.py`. The phone-trained classifier writes `size` 224 (phone training design, 2026-11-24).
- 44.7 MB: the repo's task note `docs/tasks/A2.md`, for an exported ResNet-18 test model. Export prints the real size of each file it writes ("Saved ... MB").
- A classifier kit also carries `finder.onnx` (YOLOX-Nano, 3.7 MB, from `docs/architecture/Architecture - Native core.md`). That file finds the boxes. It is extra to the model row above.

## How the owner measures speed and memory

Nobody has measured these on a real phone yet. To fill the table:

1. Make a kit with the model (see the `integrate-*.md` file for the app).
2. Run the kit on a real phone, not a simulator, in a release build. Use an older phone too: its numbers are the safe ones.
3. Run the model on the same photo at least 20 times. Drop the first run (it loads the model). Write the middle value in milliseconds.
4. Read the memory the app uses with and without the model loaded (Xcode Instruments on iPhone, Android Studio Profiler on Android). Write the difference.
5. Write the phone name and the date in the cell, next to the number, with the word "measured". Example: `42 ms, measured on <phone>, <date>`.

Until a cell has a number written this way, tell the user it is not measured yet. Offer these steps so they can measure it on their own phone.
