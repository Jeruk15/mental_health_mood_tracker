# Mental Health Mood Tracker

A privacy-focused, on-device mood tracking app that uses facial emotion detection to log daily moods and provide safe insights.

## Features

- **On-Device Emotion Detection**: Uses camera to detect 7 emotions (neutral, happy, sad, anger, fear, surprise, disgust) without storing images.
- **Local Storage**: Saves only timestamp, emotion label, and confidence score in a local SQLite database.
- **Trend Visualization**: View daily/weekly emotion distribution and trends via graphs.
- **Safe Insights**: Provides non-medical recommendations based on dominant emotions.
- **Privacy by Default**: Camera activates only on button press; no uploads; opt-in for local calibration.
- **Fallback Input**: Manual emotion entry if detection fails.

## Setup

1. Install Python 3.8+.
2. Clone or download the project.
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Run the app:
   ```
   python app.py
   ```

## Limitations

- Emotion detection accuracy depends on lighting, pose, and individual facial features.
- Not a diagnostic tool; consult professionals for mental health concerns.
- Requires camera access; works on devices with OpenCV-compatible cameras.

## Ethics and Privacy

- Data minimization: Only aggregates are stored locally.
- Transparency: Clear consent banner and indicators.
- No backend: All processing is local.
- Disclaimer: App provides general suggestions only.

## Future Improvements

- Multimodal inputs (audio, text).
- Personal calibration.
- Enhanced models for better accuracy.

## References

- DeepFace library for emotion detection.
- FER2013 dataset for model training.
- Ethical guidelines from mental health research.

## License

Open-source; use responsibly.
