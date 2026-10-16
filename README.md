# ♻️ EcoCycle – AI-Powered Device Diagnostic Platform

**EcoCycle** is an AI-powered device diagnostic platform designed to help users assess the health and performance of their laptops and smartphones. It combines system monitoring, visual diagnostics, and device connectivity tools to identify potential issues and provide useful insights into device condition.

The goal is to make device troubleshooting more accessible, encourage maintenance and repair, and support more sustainable use of electronic devices.

## ✨ Features

### 💻 Laptop Diagnostics
- Monitor CPU and memory usage.
- Retrieve system and battery information where supported.
- Analyze device performance using system-level metrics.
- Identify potential performance-related issues.

### 📱 Smartphone Diagnostics
- Connect Android devices using Android Debug Bridge (ADB).
- Retrieve available battery and device information.
- Check connectivity and device lock-related status where supported.
- Assist with basic smartphone troubleshooting.

### 🎨 Display & Touch Testing
- **Dead Pixel Testing:** Display solid RGB colors to help identify potentially defective pixels.
- **Touchscreen Testing:** Use an interactive canvas to check touch responsiveness and coverage.

### 📊 System Monitoring
- Collect system information using `psutil`.
- View CPU, RAM, and battery-related metrics where available.
- Support basic device health assessment through accessible system data.

### 🌱 Sustainability-Focused Design
- Encourage users to identify potential issues before replacing a device.
- Promote maintenance, repair, and longer device lifecycles.
- Support environmentally conscious technology usage.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Flask | Web application and backend |
| OpenCV | Computer vision capabilities |
| SQLite | Lightweight database storage |
| HTML, CSS, Bootstrap | User interface and responsive styling |
| JavaScript | Interactive display and touch tests |
| psutil | System resource and performance monitoring |
| ADB | Android device diagnostics |

## 🏗️ Project Architecture

EcoCycle combines a web-based interface with Python-powered diagnostic functionality.

```text
EcoCycle/
│
├── app.py / main.py       # Application entry point
├── templates/             # HTML templates
├── static/                # CSS, JavaScript, and assets
├── database/              # Database-related files, if applicable
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md
```

*Note: Adjust the directory structure above to match the actual files in your repository.*

## 🚀 Getting Started

### Prerequisites

Install the following before running the application:

- Python 3.9 or later
- pip
- Git
- A modern web browser
- Android Debug Bridge (ADB), if using Android diagnostic features

### 1. Clone the Repository

```bash
git clone https://github.com/Sanskriti1076/EcoCycle---AI-Powered-Device-Diagnostic-Platform.git
```

Navigate to the project directory:

```bash
cd EcoCycle---AI-Powered-Device-Diagnostic-Platform
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If your repository uses a different dependency file or has additional setup requirements, follow those instructions instead.

### 4. Configure Android Debug Bridge (Optional)

To use Android diagnostic features:

1. Install Android Platform Tools.
2. Enable Developer Options and USB debugging on your Android device.
3. Connect your device using USB.
4. Verify the connection:

```bash
adb devices
```

Approve the debugging authorization prompt on your phone if required.

### 5. Run the Application

Run the Python entry-point file used by your project. For example:

```bash
python app.py
```

Or, if your application entry point is `main.py`:

```bash
python main.py
```

Open the local URL displayed in the terminal, commonly `http://127.0.0.1:5000`, if the application uses Flask's default development server.

## 🔍 How It Works

1. **Select a device:** Choose the laptop or smartphone diagnostic functionality.
2. **Collect information:** Retrieve the system metrics and device information supported by the platform.
3. **Run diagnostic tests:** Use display tests, touchscreen interactions, and system-monitoring utilities.
4. **Review results:** Examine the collected information to help identify possible device issues.
5. **Take informed action:** Use the diagnostic insights to guide further troubleshooting, maintenance, or repair.

## 🎯 Project Objectives

- Simplify basic device health assessment.
- Make common diagnostic tests accessible through a web interface.
- Combine system monitoring with interactive hardware checks.
- Encourage device maintenance and responsible electronic consumption.
- Demonstrate practical integration of Python, web development, and device-level utilities.

## 🔐 Limitations & Notes

- Diagnostic accuracy depends on the available hardware interfaces and system permissions.
- Some battery and hardware metrics may not be available on every operating system.
- Android diagnostics require ADB configuration and user authorization.
- Display and touchscreen tests assist with manual inspection; they do not guarantee detection of every hardware defect.
- EcoCycle is a diagnostic aid, not a substitute for professional hardware inspection.

## 🔮 Future Enhancements

- AI-assisted interpretation of diagnostic results.
- Automated diagnostic reports.
- Historical device-health tracking.
- Expanded hardware testing and troubleshooting recommendations.
- Improved cross-platform compatibility.

## 👩‍💻 Author

**Sanskriti Singh**

- GitHub: [@Sanskriti1076](https://github.com/Sanskriti1076)
- LinkedIn: [Sanskriti Singh](https://www.linkedin.com/in/sanskriti-singh-071494304/)

---

*Built with Python and web technologies to make device diagnostics more accessible and encourage sustainable technology use.* ♻️
