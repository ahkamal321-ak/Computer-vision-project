
# AI Virtual Mouse 🖱️

A hand gesture-controlled virtual mouse built with Python and Computer Vision.

AI Virtual Mouse allows users to control their computer mouse using hand movements captured through a webcam. It uses MediaPipe to detect hand landmarks and OpenCV to process camera frames in real time.

## ✨ Features

- **Hand Tracking:** Detects and tracks one hand using MediaPipe.
- **Mouse Movement:** Move the mouse cursor using your index finger.
- **Left Click:** Touch your thumb and index finger together.
- **Right Click:** Touch your thumb and middle finger together.
- **Scrolling:** Use two raised fingers (index and middle) to scroll.
- **Show Desktop:** Change from an open hand to a fist to show the desktop.
- **Restore Windows:** Change from a fist back to an open hand to restore windows.
- **Desktop GUI:** A dark-themed dashboard with live camera preview, system status, and click counters.

## 🛠️ Technologies Used

- Python 3
- OpenCV
- MediaPipe
- PyAutoGUI
- CustomTkinter
- Pillow

## 📁 Project Structure

```text
Computer-vision-project/
│
├── app.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/ahkamal321-ak/Computer-vision-project.git
```

### 2. Open the project folder

```bash
cd Computer-vision-project
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 5. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## ▶️ How to Run

Make sure your webcam is connected, then run:

```bash
python app.py
```

Press the **START** button to activate the virtual mouse.

Press **STOP** to stop camera processing.

## 🖐️ Gesture Controls

| Gesture | Action |
|---|---|
| Index finger movement | Move cursor |
| Thumb + Index finger pinch | Left click |
| Thumb + Middle finger pinch | Right click |
| Index + Middle fingers raised | Scroll |
| Open hand → Fist | Show desktop |
| Fist → Open hand | Restore windows |

## 💻 System Requirements

- Windows operating system
- Python 3.12 recommended
- A working webcam
- Internet connection for installing dependencies

The desktop shortcuts use the Windows API, so the desktop toggle gestures are designed for Windows.

## 🚀 Future Improvements

- Add configurable gesture settings.
- Improve cursor movement accuracy and smoothing.
- Add more gesture controls.
- Improve the application settings and navigation.
- Add screenshots and a demonstration video.

## 👨‍💻 Author

**Ahmed Kamal Ali**

GitHub: [@ahkamal321-ak](https://github.com/ahkamal321-ak)

---

*Built as a Computer Vision project using Python.*
