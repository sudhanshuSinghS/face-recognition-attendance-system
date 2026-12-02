## Face Recognition Based Attendance System

### Setup & Running

#### First Time Setup
1. Double-click **`run_app.bat`** — this will:
   - Create a Python virtual environment (`.venv`) if missing
   - Install dependencies from `requirements.txt`
   - Start the application

#### Subsequent Runs (After First Setup)
- Double-click **`run_app_fast.bat`** — skips dependency checks for faster startup

Or run via terminal:
```
.\run_app.bat          # Full setup + run
.\run_app_fast.bat     # Fast run only
```

### Project Structure
- `main.py` — Main application
- `requirements.txt` — Python dependencies
- `run_app.bat` — Full setup launcher
- `run_app_fast.bat` — Fast launcher (after first setup)
- `.venv/` — Python virtual environment (created automatically)
- `TrainingImage/` — Stores captured face images
- `StudentDetails/` — Stores student registration data
- `TrainingImageLabel/` — Stores trained face recognizer model
- `Attendance/` — Stores attendance records

### Features
1. **Register New Students** — Capture face images and store profile
2. **Take Attendance** — Recognize faces and mark attendance
3. **Change Password** — Protect access to training

### System Requirements
- Python 3.12+
- Windows
- Webcam
- `haarcascade_frontalface_default.xml` (included)

### Fixed Issues
- ✅ Resolved import errors (`cv2`, `PIL`, `numpy`, `pandas`)
- ✅ Replaced hardcoded paths with project-relative paths
- ✅ All file operations now work from project folder
- ✅ Automated setup with virtual environment
