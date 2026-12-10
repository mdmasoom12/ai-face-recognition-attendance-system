"""
AI Face Recognition Attendance System
Run: python attendance_system.py
"""
from pathlib import Path
import re
import sqlite3
import time
from datetime import date, datetime

import cv2
import face_recognition
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
KNOWN_FACES_DIR = BASE_DIR / "known_faces"
DB_PATH = BASE_DIR / "attendance.db"
FRAME_SCALE = 0.5
TOLERANCE = 0.50
PROCESS_EVERY_N_FRAMES = 2


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    KNOWN_FACES_DIR.mkdir(exist_ok=True)
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Present'
            )
        """)
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_attendance_name_date
            ON attendance(name, date)
        """)


def mark_attendance(name: str) -> bool:
    today = date.today().isoformat()
    now = datetime.now().strftime("%H:%M:%S")
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT OR IGNORE INTO attendance (name, date, time) VALUES (?, ?, ?)",
            (name, today, now),
        )
    if cursor.rowcount:
        print(f"[PRESENT] {name} | {today} {now}")
        return True
    return False


def show_today_report():
    today = date.today().isoformat()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT name, time, status FROM attendance WHERE date=? ORDER BY time",
            (today,),
        ).fetchall()
    print(f"\n--- Attendance Report: {today} ---")
    if not rows:
        print("No attendance recorded yet.")
    for name, marked_time, status in rows:
        print(f"{name:<24} {marked_time}  {status}")
    print(f"Total: {len(rows)}\n")


def display_name(filename: str) -> str:
    stem = Path(filename).stem
    # Files such as masoom_1.jpg, masoom_2.jpg are samples of one person.
    stem = re.sub(r"_\d+$", "", stem)
    return stem.replace("_", " ").title()


def load_known_faces():
    encodings, names = [], []
    supported = {".jpg", ".jpeg", ".png", ".webp"}
    KNOWN_FACES_DIR.mkdir(exist_ok=True)

    for path in sorted(KNOWN_FACES_DIR.iterdir()):
        if not path.is_file() or path.suffix.lower() not in supported:
            continue
        try:
            image = face_recognition.load_image_file(str(path))
            found = face_recognition.face_encodings(image)
            if not found:
                print(f"[WARN] No face found in {path.name}; skipped.")
                continue
            encodings.append(found[0])
            names.append(display_name(path.name))
            print(f"[LOADED] {names[-1]} ({path.name})")
        except Exception as exc:
            print(f"[WARN] Could not read {path.name}: {exc}")
    return encodings, names


def best_match(encoding, known_encodings, known_names):
    if not known_encodings:
        return "Unknown", None
    distances = face_recognition.face_distance(known_encodings, encoding)
    # Multiple registered samples belonging to one person are grouped together.
    person_distances = {}
    for distance, name in zip(distances, known_names):
        person_distances[name] = min(person_distances.get(name, 1.0), float(distance))
    name, distance = min(person_distances.items(), key=lambda item: item[1])
    if distance <= TOLERANCE:
        return name, max(0, min(100, round((1 - distance) * 100)))
    return "Unknown", None


def run():
    print("\n=== AI Face Recognition Attendance System ===")
    init_db()
    print("[INFO] Loading registered faces...")
    known_encodings, known_names = load_known_faces()
    print(f"[INFO] {len(set(known_names))} registered identity/identities loaded.")

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("[ERROR] Webcam could not be opened. Check the camera or try index 1.")
        return

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    print("[INFO] Press Q to quit | R to show today's report")

    frame_count = 0
    face_locations, labels = [], []
    try:
        while True:
            success, frame = camera.read()
            if not success:
                print("[ERROR] Failed to read a webcam frame.")
                break

            frame_count += 1
            if frame_count % PROCESS_EVERY_N_FRAMES == 0:
                small = cv2.resize(frame, None, fx=FRAME_SCALE, fy=FRAME_SCALE)
                rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                face_locations = face_recognition.face_locations(rgb, model="hog")
                face_encodings = face_recognition.face_encodings(rgb, face_locations)
                labels = []
                for encoding in face_encodings:
                    name, confidence = best_match(encoding, known_encodings, known_names)
                    if name != "Unknown":
                        mark_attendance(name)
                        labels.append(f"{name} ({confidence}%)")
                    else:
                        labels.append(name)

            scale = round(1 / FRAME_SCALE)
            for (top, right, bottom, left), label in zip(face_locations, labels):
                top, right, bottom, left = [v * scale for v in (top, right, bottom, left)]
                color = (0, 190, 0) if label != "Unknown" else (0, 0, 220)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 32), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, label, (left + 6, bottom - 8),
                            cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)

            timestamp = datetime.now().strftime("%d-%b-%Y  %H:%M:%S")
            cv2.putText(frame, timestamp, (10, 28), cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Registered people: {len(set(known_names))}",
                        (10, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 1)
            cv2.putText(frame, "Q: Quit | R: Today's report",
                        (10, frame.shape[0] - 12), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (220, 220, 220), 1)
            cv2.imshow("AI Face Recognition Attendance", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("r"):
                show_today_report()
    finally:
        camera.release()
        cv2.destroyAllWindows()
    show_today_report()
    print("[INFO] Application closed.")


if __name__ == "__main__":
    init_db()
    run()
