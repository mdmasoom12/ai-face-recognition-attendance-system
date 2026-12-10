# 🎓 AI Face Recognition Attendance System

An AI-powered attendance application built with **Python, OpenCV, face-recognition, and SQLite**. It recognizes registered people through a webcam, records attendance once per person per day, and lets you view or export attendance reports.

## ✨ Features

- Real-time face detection and recognition using a webcam.
- Register a person using a webcam or an existing image.
- Support multiple face samples for one person.
- Prevent duplicate attendance entries for the same person on the same date.
- Store attendance locally in an SQLite database (created automatically).
- View today's report, a selected date, or all records.
- Export attendance records to CSV.
- Unknown faces are displayed as `Unknown`.

## 📁 Project Structure

```text
ai-face-recognition-attendance-system/
├── demo/
│   └── face-recognition-demo.mp4
├── screenshots/
│   └── attendance-report.png
├── attendance_system.py   # Live face recognition and attendance
├── register_face.py       # Register people and face samples
├── view_reports.py        # View and export attendance reports
├── requirements.txt       # Python dependencies
├── README.md
├── .gitignore             # Excludes local database and face images
└── known_faces/
    └── .gitkeep           # Keep the empty folder in Git
```

`attendance.db` is generated automatically when the application first runs. Face images are stored locally in `known_faces/`. **Neither personal face images nor attendance records should be committed to a public repository.**

## 🧰 Requirements

- Python 3.8 or newer (check compatibility of `dlib`/`face-recognition` with your Python version).
- A working webcam.
- CMake and a C++ build toolchain may be required to install `dlib`, which is used by `face-recognition`.

### Windows setup

Open PowerShell in the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install the Visual Studio C++ Build Tools and CMake if `dlib` cannot be installed from a compatible prebuilt wheel. Installation support depends on your Python version and platform.

## 🚀 Usage

### 1. Register a person

Capture one webcam image:

```powershell
python register_face.py --name "Md Masoom"
```

Capture multiple samples for the same person (recommended):

```powershell
python register_face.py --name "Md Masoom" --samples 3
```

The webcam window accepts **SPACE** to capture and **Q** to cancel. The program saves files such as `md_masoom_1.jpg`, `md_masoom_2.jpg`, and `md_masoom_3.jpg`. These samples are treated as one identity during recognition.

Register from an existing image:

```powershell
python register_face.py --name "Md Masoom" --image "C:\path\to\photo.jpg"
```

Use a clear image containing exactly one visible face. Do not add someone else's face without their permission.

### 2. Run attendance recognition

```powershell
python attendance_system.py
```

| Key | Action |
|---|---|
| `Q` | Quit the application |
| `R` | Print today's attendance report in the terminal |

The first successful recognition of a person on a date creates their attendance entry. Later recognitions that same day do not create duplicates.

### 3. View attendance reports

Today's report:

```powershell
python view_reports.py
```

A particular date:

```powershell
python view_reports.py --date 2026-12-09
```

All records:

```powershell
python view_reports.py --all
```

Export today's records:

```powershell
python view_reports.py --export attendance_report.csv
```

Export all records:

```powershell
python view_reports.py --all --export all_attendance.csv
```

## ⚙️ Configuration

You can adjust these constants near the top of `attendance_system.py`:

| Setting | Default | Purpose |
|---|---:|---|
| `FRAME_SCALE` | `0.5` | Resize webcam frames to improve processing speed |
| `TOLERANCE` | `0.50` | Face distance threshold; lower values are stricter |
| `PROCESS_EVERY_N_FRAMES` | `2` | Run recognition on every Nth frame |

Recognition confidence is a simple display score derived from face distance; it is **not** a calibrated probability of identity.

## 🗄️ Data and privacy

- Attendance data is stored in the local `attendance.db` SQLite file.
- Registered face images are stored in `known_faces/`.
- `.gitignore` excludes the database and all face images by default.
- Keep biometric data private, obtain consent before registering people, and do not publish personal face images or attendance records.

## 🛠️ Troubleshooting

| Issue | What to try |
|---|---|
| `dlib` installation fails | Install CMake and Visual Studio C++ Build Tools; verify your Python version is supported |
| Webcam does not open | Close other camera apps; try changing `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)` |
| Face is not detected | Improve lighting and use a clear, front-facing view |
| A known person appears as `Unknown` | Register additional clear samples and review `TOLERANCE` |
| No attendance report appears | Register a face, run recognition, and check that the webcam can see the person |

## 📌 Limitations

This is a prototype for learning and demonstration. Lighting, camera quality, pose, and face-image quality can affect recognition. Face recognition can make mistakes; do not use this project as the sole basis for consequential attendance or identity decisions.

## 🎥 Project Demo

Watch the AI Face Recognition Attendance System in action.

[▶️ Watch / Download Demo Video](demo/face-recognition-demo.mp4)

## 📸 Attendance Report

The system records attendance with the person's name, date, time, and status.

![Attendance Report](screenshots/attendance-report.png)

---

**Built with Python, OpenCV, face-recognition, NumPy, and SQLite.**