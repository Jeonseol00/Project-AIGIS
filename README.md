# 🛡️ AIGIS: Autonomous Intelligent Guardian & Interception System

![AIGIS Banner](https://media.discordapp.net/attachments/1045329677360824371/1176856245345595452/HUD_Banner.gif)

> **The Next-Gen Cybersecurity Agent for 5G-Connected Communities.** > *Powered by Google Gemini 2.5 Flash, MySQL, and Python.*

---

## 🌐 Overview
AIGIS is not just a bot; it is an **Autonomous Security Agent** designed for the high-speed era of **5G and AI**. 

Traditional security bots rely on static keyword lists (slow updates). AIGIS uses a **Hybrid Edge-Cloud Architecture** to detect, analyze, and neutralize threats in milliseconds.

### 🚀 Key Technologies
* **Hyper-Fast Vision AI:** Detects QR Code phishing & NSFW images in real-time using **Google Gemini Multimodal**.
* **Self-Evolving Defense (War Room):** An internal adversarial AI simulation ("Red Team" vs "Blue Team") that generates new regex defense rules automatically—no human intervention needed.
* **Edge-Cloud Hybrid Storage:** Uses **MySQL** for ultra-low latency rule matching (The Edge) while offloading heavy analysis to Cloud AI.
* **Resilience Protocol (Lazarus):** Automatically rebuilds deleted channels/roles instantly if a server is nuked.

---

## 🧠 System Architecture (The OODA Loop)

AIGIS operates on the military-grade **Observe-Orient-Decide-Act** loop:

1.  **👁️ OBSERVE (Sentinel):** Monitors high-throughput data streams (Text & Images) via Discord Gateway.
2.  **🧠 ORIENT (War Room):** Analyzes context. "Is this a new phishing pattern?" -> Updates SQL Database.
3.  **⚖️ DECIDE (Zero Trust):** "Is this user trusted?" Checks behavior against Whitelist & Enforcer policies.
4.  **⚔️ ACT (Active Defense):** Auto-bans threats, isolates compromised admins (Shadowban), or locks down the server (Defcon 1).

---

## ✨ Core Features

| Module | Function | Technology |
| :--- | :--- | :--- |
| **SENTINEL** | "The Eye". Scans images/text for threats. | Gemini Vision + Regex |
| **WAR ROOM** | "The Brain". Simulates attacks to learn new rules. | Generative AI Loop |
| **LAZARUS** | "The Healer". Backups & Restores server config. | JSON Serialization |
| **INSURGENCY** | "The Fail-safe". Emergency communication uplink. | Webhook |
| **ANALYTICS** | "The Face". Visualizes threat data. | Matplotlib + MySQL |

---

## 🛠️ Installation (Local Deployment)

### Prerequisites
* Python 3.10+
* MySQL Server
* Google Gemini API Key

### Steps
1.  **Clone Repository**
    ```bash
    git clone [https://github.com/username/Project-AIGIS.git](https://github.com/username/Project-AIGIS.git)
    cd Project-AIGIS
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Database Setup**
    Create a MySQL database named `aigis_db` and update the credentials in `cogs/database.py`.

4.  **Launch AIGIS**
    ```bash
    python main.py
    ```
    *Note: The system will automatically migrate SQL tables and organize data files.*

---

## 📊 Visual Analytics
Check the real-time threat distribution directly from Discord:
`!intel chart`

*(Insert screenshot of your Pie Chart here)*

---

## 🏆 Hackathon Roadmap (2026 Vision)
* **Phase 1 (Current):** SQL Migration & Vision AI Implementation.
* **Phase 2:** Real-time Voice Sentiment Analysis (5G Use Case).
* **Phase 3:** Web Dashboard Integration (Next.js).

---

**Built with ❤️ by [Jeonseol] for the Future of Digital Safety.**