♻️ EcoCycle – AI-Powered Device Diagnostic Platform
EcoCycle is an AI-powered device diagnostic platform designed to help users assess the health and performance of their laptops and smartphones. It combines system monitoring, visual diagnostics, and device connectivity tools to identify potential issues and provide useful insights into device condition.

The goal is to make device troubleshooting more accessible, encourage maintenance and repair, and support more sustainable use of electronic devices.
✨ Features
💻 Laptop Diagnostics
- Monitor CPU and memory usage.
- Retrieve system and battery information where supported.
- Analyze device performance using system-level metrics.
- Identify potential performance-related issues.
📱 Smartphone Diagnostics
- Connect Android devices using Android Debug Bridge (ADB).
- Retrieve available battery and device information.
- Check connectivity and device lock-related status where supported.
- Assist with basic smartphone troubleshooting.
🎨 Display & Touch Testing
- Dead Pixel Testing: Display solid RGB colors to help identify potentially defective pixels.
- Touchscreen Testing: Use an interactive canvas to check touch responsiveness and coverage.
📊 System Monitoring
- Collect system information using psutil.
- View CPU, RAM, and battery-related metrics where available.
- Support basic device health assessment through accessible system data.
🌱 Sustainability-Focused Design
- Encourage users to identify potential issues before replacing a device.
- Promote maintenance, repair, and longer device lifecycles.
- Support environmentally conscious technology usage.
🖼️ Project Screenshots
The screenshots below show the EcoCycle interface and its device diagnostic features.
1. Device Diagnostic Tool – Initial Screen
The test configuration panel lets users choose a device type and select the diagnostics they want to run. The results panel displays the test output.
<img width="1894" height="910" alt="Screenshot 2026-02-18 213915" src="https://github.com/user-attachments/assets/25367559-c1bb-4ee5-a324-1822e4707d58" />

2. Shop by Category
The home page groups available listings into categories such as Clothing, Electronics, Furniture, Books, Sports, Home Decor, Automotive, and Pet Supplies.
<img width="1870" height="907" alt="Screenshot 2026-02-18 214058" src="https://github.com/user-attachments/assets/37a19e95-bcea-4aec-b2ed-524a788c46a5" />

3. How EcoCycle Works
A four-step overview of the listing flow: list an item, receive AI-assisted pricing, use geo-tagging to help nearby buyers find it, and connect to complete the sale.
<img width="1870" height="801" alt="Screenshot 2026-02-18 214108" src="https://github.com/user-attachments/assets/0c48a296-c81e-4162-bc71-62f09b3d36e0" />

4. Dead Pixel Test
The display test presents solid red, green, blue, white, black, and grey patterns to help users manually inspect the screen for defective pixels.
<img width="1042" height="673" alt="Screenshot 2026-12-17 212211" src="https://github.com/user-attachments/assets/f0b44b60-433a-475b-b832-bf9725f11edf" />

5. Touchscreen Test
The interactive canvas is divided into touch zones so users can draw across the screen and check touch responsiveness and coverage.
<img width="1042" height="673" alt="Screenshot 2026-12-17 212211" src="https://github.com/user-attachments/assets/00851879-22a6-4893-a4c3-55f1f6a14899" />

6. Android Device Information – Connection
The Android diagnostic view shows the ADB connection status and the device information retrieved from a connected phone.
<img width="866" height="552" alt="Screenshot 2026-12-17 212230" src="https://github.com/user-attachments/assets/790fd0c7-485a-4841-8009-0c17c9216622" />

7. Android Device Information – Results
An example of the Android device information panel after a USB debugging connection has been authorised.
<img width="1052" height="655" alt="Screenshot 2026-12-17 212225" src="https://github.com/user-attachments/assets/420bac6b-87e7-4a18-851e-1e07376f1d52" />


🛠️ Tech Stack
Technology	Purpose
Python	Core application logic
Flask	Web application and backend
OpenCV	Computer vision capabilities
SQLite	Lightweight database storage
HTML, CSS, Bootstrap	User interface and responsive styling
JavaScript	Interactive display and touch tests
psutil	System resource and performance monitoring
ADB	Android device diagnostics


🏗️ Project Architecture
EcoCycle combines a web-based interface with Python-powered diagnostic functionality.
EcoCycle/
│
├── app.py / main.py       # Application entry point
├── templates/             # HTML templates
├── static/                # CSS, JavaScript, and assets
├── database/              # Database-related files, if applicable
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md
Note: Adjust the directory structure above to match the actual files in your repository.


🚀 Getting Started
Prerequisites
Install the following before running the application:
- Python 3.9 or later
- pip
- Git
- A modern web browser
- Android Debug Bridge (ADB), if using Android diagnostic features
1. Clone the Repository
git clone https://github.com/Sanskriti1076/EcoCycle---AI-Powered-Device-Diagnostic-Platform.git
Navigate to the project directory:
cd EcoCycle---AI-Powered-Device-Diagnostic-Platform
2. Create a Virtual Environment
python -m venv venv
Activate it on Windows:
venv\Scripts\activate
On macOS or Linux:
source venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
If your repository uses a different dependency file or has additional setup requirements, follow those instructions instead.
4. Configure Android Debug Bridge (Optional)
To use Android diagnostic features:
1. Install Android Platform Tools.
2. Enable Developer Options and USB debugging on your Android device.
3. Connect your device using USB.
4. Verify the connection:
adb devices
Approve the debugging authorization prompt on your phone if required.
5. Run the Application
Run the Python entry-point file used by your project. For example:
python app.py
Or, if your application entry point is main.py:
python main.py
Open the local URL displayed in the terminal, commonly http://127.0.0.1:5000, if your application uses Flask's default development server.


🔍 How It Works
1. Select a device: Choose the laptop or smartphone diagnostic functionality.
2. Collect information: Retrieve the system metrics and device information supported by the platform.
3. Run diagnostic tests: Use display tests, touchscreen interactions, and system-monitoring utilities.
4. Review results: Examine the collected information to help identify possible device issues.
5. Take informed action: Use the diagnostic insights to guide further troubleshooting, maintenance, or repair.


🎯 Project Objectives
- Simplify basic device health assessment.
- Make common diagnostic tests accessible through a web interface.
- Combine system monitoring with interactive hardware checks.
- Encourage device maintenance and responsible electronic consumption.
- Demonstrate practical integration of Python, web development, and device-level utilities.

  
🔐 Limitations & Notes
- Diagnostic accuracy depends on the available hardware interfaces and system permissions.
- Some battery and hardware metrics may not be available on every operating system.
- Android diagnostics require ADB configuration and user authorization.
- Display and touchscreen tests assist with manual inspection; they do not guarantee detection of every hardware defect.
- EcoCycle is a diagnostic aid, not a substitute for professional hardware inspection.
🔮 Future Enhancements
- AI-assisted interpretation of diagnostic results.
- Automated diagnostic reports.
- Historical device-health tracking.
- Expanded hardware testing and troubleshooting recommendations.
- Improved cross-platform compatibility.

  
👩‍💻 Author
Sanskriti Singh
- GitHub: @Sanskriti1076
- LinkedIn: Sanskriti Singh
Built with Python and web technologies to make device diagnostics more accessible and encourage sustainable technology use. ♻️
