# Face Recognition Based Attendance System

An automated attendance tracking system built with Python using Haar Cascade face detection (`haarcascade_frontalface_default.xml`), face training, and attendance logging.

---

## Project Structure

```text
face-recognition-attendance-system/
├── Attendance/                           # Generated attendance records
├── StudentDetails/                       # Registered student details
├── TrainingImage/                        # Captured face images for training
├── TrainingImageLabel/                   # Trained face recognition model data
├── presentation/                         # Project presentation files
├── tools/                                # Helper scripts and utilities
├── main.py                               # Main application entry point
├── haarcascade_frontalface_default.xml   # OpenCV Haar Cascade face detector
├── requirements.txt                      # Python dependencies
├── run_app.bat                           # Windows launcher script
├── run_app_fast.bat                      # Fast Windows launcher script
├── SETUP.md                              # Detailed setup notes
└── LICENSE                               # Project license
```

---

## Prerequisites

- **Python 3.x**
- **Webcam** (for capturing training images and recognizing faces)

---

## Getting Started (Windows)

### 1. Clone the repository

```bash
git clone [https://github.com/sudhanshuSinghS/face-recognition-attendance-system.git](https://github.com/sudhanshuSinghS/face-recognition-attendance-system.git)
cd face-recognition-attendance-system
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the application

Run directly with Python:

```bash
python main.py
```

Or use the included Windows batch launchers:

- `run_app.bat`
- `run_app_fast.bat`

*(See `SETUP.md` for additional setup instructions.)*

---

## License

This project is licensed under the terms in the [LICENSE](LICENSE) file.

---

## Author

- **Sudhanshu Singh** — [sudhanshuSinghS](https://github.com/sudhanshuSinghS)
