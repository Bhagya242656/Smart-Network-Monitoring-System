# 🌐 Smart Network Monitoring System

A Flask-based web application that monitors network devices in real time, tracking their online/offline status through automated ping checks — with a live auto-refreshing dashboard, network auto-discovery, and full device management.

## 🔗 Live Demo

**Live App:** https://smart-network-monitoring-system.onrender.com  
*(Login: username `admin`, password `admin123`)*

**GitHub Repo:** https://github.com/Bhagya242656/smart-Network-Monitoring-System

*Note: The free hosting tier may take 30-50 seconds to "wake up" if it hasn't been visited recently.*

**Note:** In the live demo, status and scan results are simulated. Run locally for real ping monitoring.

![Dashboard](dashboard.png.png)
## 🚀 Features

- ✅ Real-time device status monitoring (online/offline) via ICMP ping
- ✅ Login authentication to protect the dashboard
- ✅ Auto-refreshing dashboard (updates every 10 seconds, no page reload)
- ✅ Add/Delete devices directly from the web UI
- ✅ Network auto-discovery — scans the local subnet and finds all active devices
- ✅ Live status chart (online vs offline vs unknown)
- ✅ On-screen alert banner when a device goes offline
- ✅ Mobile responsive design
- ✅ SQLite database for persistent storage
- ✅ Deployed live on Render

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Networking | ICMP ping via Python subprocess, multithreaded subnet scanning |
| Deployment | Render (Gunicorn) |

## ⚙️ How It Works

1. Devices are added with a name and IP address (manually or via network scan)
2. A background check pings each device every 10 seconds
3. Status (online/offline) and last-checked timestamp are updated in the database
4. The dashboard reflects live status changes without manual refresh
5. An alert banner appears if a device transitions from online to offline

## 🏃 Running Locally

```bash
# Clone the repository
git clone https://github.com/Bhagya242656/smart-Network-Monitoring-System.git
cd smart-Network-Monitoring-System

# Install dependencies
pip install -r requirements.txt

# Initialize the database
python database/init_db.py

# Run the app
python app.py
