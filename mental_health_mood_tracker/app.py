import subprocess
import sys

# Check and install dependencies if missing
try:
    import tkinter as tk
    from tkinter import messagebox, simpledialog
    import cv2
    from deepface import DeepFace
    import sqlite3
    import datetime
    import matplotlib.pyplot as plt
    from collections import Counter
    import numpy as np
    from PIL import Image, ImageTk
    import threading
    import time
except ImportError:
    print("Installing required dependencies...")
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    # Re-import after installation
    import tkinter as tk
    from tkinter import messagebox, simpledialog
    import cv2
    from deepface import DeepFace
    import sqlite3
    import datetime
    import matplotlib.pyplot as plt
    from collections import Counter
    import numpy as np
    from PIL import Image, ImageTk
    import threading
    import time

# Database setup
def init_db():
    conn = sqlite3.connect('mood_tracker.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS moods (
                    id INTEGER PRIMARY KEY,
                    timestamp TEXT,
                    emotion TEXT,
                    confidence REAL
                )''')
    conn.commit()
    conn.close()

# Function to detect emotion from current frame
def detect_emotion():
    global current_frame
    if current_frame is None:
        return None, None

    emotions = []
    confidences = []
    for _ in range(3):  # Use current frame 3 times for consistency
        frame = current_frame.copy()
        # Check brightness
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        if brightness < 50:
            continue  # Skip low light frames

        # Detect face
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        if len(faces) == 0:
            continue  # No face, skip

        # Analyze emotion
        try:
            result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
            if result:
                emotion = result[0]['dominant_emotion']
                confidence = result[0]['emotion'][emotion]
                emotions.append(emotion)
                confidences.append(confidence)
        except:
            pass

    if not emotions:
        return None, None
    else:
        # Majority vote for emotion
        emotion = Counter(emotions).most_common(1)[0][0]
        confidence = np.mean(confidences)

    return emotion, confidence

# Global variables for camera and UI
cap = None
camera_label = None
emotion_label = None
running = True
current_frame = None

# Function to start camera
def start_camera():
    global cap, camera_label, emotion_label, current_frame
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Error", "Cannot access camera.")
        return

    def update_frame():
        global current_frame
        if not running:
            return
        ret, frame = cap.read()
        if ret:
            current_frame = frame.copy()
            # Convert to RGB for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((320, 240))
            imgtk = ImageTk.PhotoImage(image=img)
            camera_label.imgtk = imgtk
            camera_label.configure(image=imgtk)
        camera_label.after(100, update_frame)  # Update every 100ms

    update_frame()

# Function to auto scan emotion every 10 seconds
def auto_scan_emotion():
    global running
    while running:
        emotion, confidence = detect_emotion()
        if emotion:
            timestamp = datetime.datetime.now().isoformat()
            conn = sqlite3.connect('mood_tracker.db')
            c = conn.cursor()
            c.execute("INSERT INTO moods (timestamp, emotion, confidence) VALUES (?, ?, ?)", (timestamp, emotion, confidence))
            conn.commit()
            conn.close()
            # Update UI label silently
            emotion_label.config(text=f"Current Emotion: {emotion.capitalize()} ({confidence:.2f})")
        time.sleep(1)

# Function to stop camera
def stop_camera():
    global cap, running
    running = False
    if cap:
        cap.release()

# Function to show graphs
def show_graphs():
    conn = sqlite3.connect('mood_tracker.db')
    c = conn.cursor()
    c.execute("SELECT timestamp, emotion FROM moods WHERE timestamp >= date('now', '-7 days')")
    data = c.fetchall()
    conn.close()

    if not data:
        messagebox.showinfo("No Data", "No mood logs in the last 7 days.")
        return

    dates = [datetime.datetime.fromisoformat(row[0]).date() for row in data]
    emotions = [row[1] for row in data]

    # Daily trend
    emotion_counts = Counter(emotions)
    labels = list(emotion_counts.keys())
    sizes = list(emotion_counts.values())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
    ax1.set_title('Emotion Distribution (Last 7 Days)')

    # Trend over days
    date_emotion = {}
    for date, emo in zip(dates, emotions):
        if date not in date_emotion:
            date_emotion[date] = []
        date_emotion[date].append(emo)

    sorted_dates = sorted(date_emotion.keys())
    dominant_emotions = [Counter(date_emotion[d]).most_common(1)[0][0] for d in sorted_dates]
    ax2.plot(sorted_dates, [list(emotion_counts.keys()).index(e) for e in dominant_emotions], marker='o')
    ax2.set_yticks(range(len(emotion_counts)))
    ax2.set_yticklabels(list(emotion_counts.keys()))
    ax2.set_title('Daily Dominant Emotion Trend')
    ax2.set_xlabel('Date')

    plt.show()

# Function for insights and recommendations
def show_insights():
    conn = sqlite3.connect('mood_tracker.db')
    c = conn.cursor()
    c.execute("SELECT emotion FROM moods WHERE timestamp >= date('now', '-7 days')")
    data = c.fetchall()
    conn.close()

    if not data:
        messagebox.showinfo("No Data", "No mood logs in the last 7 days.")
        return

    emotions = [row[0] for row in data]
    dominant = Counter(emotions).most_common(1)[0][0]
    summary = f"Dominant emotion in last 7 days: {dominant.capitalize()}."

    recommendations = {
        'happy': ["Continue positive activities.", "Share your joy with others.", "Practice gratitude."],
        'sad': ["Try a short walk in nature.", "Practice deep breathing (4-7-8).", "Journal your thoughts."],
        'anger': ["Take a moment to breathe.", "Go for a run.", "Listen to calming music."],
        'fear': ["Ground yourself with 5-4-3-2-1 exercise.", "Talk to a friend.", "Practice mindfulness."],
        'surprise': ["Reflect on the event.", "Embrace the unexpected.", "Share the story."],
        'disgust': ["Focus on what you can control.", "Clean your space.", "Engage in a hobby."],
        'neutral': ["Add some variety to your day.", "Try a new activity.", "Connect with loved ones."]
    }

    recs = recommendations.get(dominant, ["Stay mindful.", "Seek professional help if needed."])
    insight = f"{summary}\n\nRecommendations:\n- {recs[0]}\n- {recs[1]}\n- {recs[2]}\n\nDisclaimer: This is not a diagnostic tool. Consult professionals for mental health concerns."
    messagebox.showinfo("Insights", insight)

# Function for help
def show_help():
    help_text = "If you're feeling distressed, contact local mental health services or hotlines.\n\nThis app is for personal tracking only and not a substitute for professional advice."
    messagebox.showinfo("Help", help_text)

# Function to delete all mood history
def delete_history():
    result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete all mood history? This action cannot be undone.")
    if result:
        conn = sqlite3.connect('mood_tracker.db')
        c = conn.cursor()
        c.execute("DELETE FROM moods")
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", "All mood history has been deleted.")

# Main UI
def main():
    global camera_label, emotion_label
    init_db()
    root = tk.Tk()
    root.title("Mental Health Mood Tracker")
    root.geometry("800x600")

    # Consent banner
    consent = tk.Label(root, text="Mood detection runs on your device. Only labels and scores are saved. This is not a diagnostic tool.", wraplength=780, justify="center")
    consent.pack(pady=10)

    # Camera display
    camera_label = tk.Label(root)
    camera_label.pack(pady=10)

    # Current emotion label
    emotion_label = tk.Label(root, text="Current Emotion: Detecting...", font=("Arial", 14))
    emotion_label.pack(pady=10)

    # Buttons
    graph_btn = tk.Button(root, text="View Trends", command=show_graphs)
    graph_btn.pack(pady=10)

    insight_btn = tk.Button(root, text="Get Insights", command=show_insights)
    insight_btn.pack(pady=10)

    delete_btn = tk.Button(root, text="Delete History", command=delete_history)
    delete_btn.pack(pady=10)

    help_btn = tk.Button(root, text="Need Help?", command=show_help)
    help_btn.pack(pady=10)

    # Start camera and auto scan
    start_camera()
    threading.Thread(target=auto_scan_emotion, daemon=True).start()

    # Handle window close
    root.protocol("WM_DELETE_WINDOW", lambda: (stop_camera(), root.destroy()))

    root.mainloop()

if __name__ == "__main__":
    main()
