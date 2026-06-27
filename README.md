# 🤖 Smart AI Assistant

> A professional rule-based AI chatbot with a modern Tkinter GUI, SQLite database, voice assistant, admin panel, and analytics dashboard — built entirely in Python.

---

## 📁 Project Structure

```
smart_ai_assistant/
│
├── main.py                    # ← Entry point
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── src/
│   ├── __init__.py
│   ├── chatbot.py             # Core rule-based AI logic + knowledge base
│   ├── database_manager.py    # SQLite CRUD (Users, Chats, FAQs, Analytics)
│   ├── analytics_manager.py   # Usage tracking & dashboard reports
│   ├── voice_assistant.py     # STT (SpeechRecognition) + TTS (pyttsx3)
│   ├── export_utils.py        # Export chat history to PDF (ReportLab)
│   └── gui_manager.py         # Full Tkinter GUI (login, chat, admin, settings)
│
├── database/
│   └── chatbot.db             # Auto-created SQLite database
│
└── exports/
    └── *.pdf / *.txt          # Exported chat files
```

---

## ✨ Features

| Category            | What's included                                              |
|---------------------|--------------------------------------------------------------|
| **Core Chat**       | Greetings, farewells, help menu, graceful unknowns           |
| **Memory**          | Remembers your name & last topic within a session            |
| **Knowledge Base**  | Python, C++, JavaScript, DSA, ML/AI, Career, Internships     |
| **Sentiment**       | Detects happy / sad / angry / stressed / confused / excited  |
| **Multi-Language**  | English, Hindi, Marathi (switchable mid-session)             |
| **Voice**           | Speech-to-text input, text-to-speech output (toggle)         |
| **Chat History**    | Saved in SQLite; searchable; exportable to PDF               |
| **Analytics**       | Total messages, users, top questions, command frequency       |
| **Admin Panel**     | Add / Edit / Delete / View FAQs                              |
| **User Auth**       | Register + Login with SQLite-stored credentials              |
| **Dark / Light**    | Theme toggled at runtime — no restart needed                 |
| **Export**          | Chat history → PDF (ReportLab) or .txt fallback              |

---

## 🚀 Installation

### 1. Clone / Download the project

```bash
git clone https://github.com/yourname/smart-ai-assistant.git
cd smart-ai-assistant
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** `tkinter` ships with the standard Python installer on Windows & macOS.  
> On Ubuntu/Debian: `sudo apt install python3-tk`

Voice features (`SpeechRecognition`, `pyttsx3`, `pyaudio`) are optional — the app runs fine without them.

### 4. Run the app

```bash
python main.py
```

---

## 🗄 Database Schema

### `users`
| Column      | Type    | Notes                |
|-------------|---------|----------------------|
| id          | INTEGER | Primary key          |
| username    | TEXT    | Unique               |
| password    | TEXT    |                      |
| created_at  | TEXT    | ISO datetime         |
| last_login  | TEXT    | ISO datetime         |

### `chat_history`
| Column    | Type    | Notes          |
|-----------|---------|----------------|
| id        | INTEGER | Primary key    |
| username  | TEXT    |                |
| user_msg  | TEXT    |                |
| bot_reply | TEXT    |                |
| timestamp | TEXT    | ISO datetime   |
| language  | TEXT    | en / hi / mr   |

### `faqs`
| Column   | Type    | Notes          |
|----------|---------|----------------|
| id       | INTEGER | Primary key    |
| question | TEXT    |                |
| answer   | TEXT    |                |
| category | TEXT    |                |
| added_by | TEXT    |                |

### `analytics`
| Column       | Type    | Notes          |
|--------------|---------|----------------|
| id           | INTEGER | Primary key    |
| event_type   | TEXT    | login / message / command |
| event_detail | TEXT    |                |
| username     | TEXT    |                |
| timestamp    | TEXT    | ISO datetime   |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      GUIManager                         │
│  (Login · Chat · History · Analytics · Admin · Settings)│
└───────────┬─────────────┬──────────────┬────────────────┘
            │             │              │
      ┌─────▼────┐  ┌─────▼──────┐  ┌──▼───────────┐
      │ ChatBot  │  │ Analytics  │  │VoiceAssistant│
      │          │  │ Manager    │  │ (STT + TTS)  │
      └─────┬────┘  └─────┬──────┘  └──────────────┘
            │             │
      ┌─────▼─────────────▼─────┐
      │     DatabaseManager     │
      │        (SQLite)         │
      │ users · chat_history    │
      │ faqs  · analytics       │
      └─────────────────────────┘
                  │
          ┌───────▼────────┐
          │  export_utils  │
          │ (PDF / .txt)   │
          └────────────────┘
```

---

## 🎯 OOP Class Overview

| Class               | Responsibility                                          |
|---------------------|---------------------------------------------------------|
| `ChatBot`           | Rule-based responses, keyword matching, session memory |
| `DatabaseManager`   | SQLite CRUD for all 4 tables                           |
| `AnalyticsManager`  | Event logging & formatted reports                      |
| `VoiceAssistant`    | STT / TTS with graceful degradation                    |
| `GUIManager`        | Full Tkinter GUI lifecycle management                  |

---

## 💬 Chat Examples

```
You: My name is Sahil
Bot: 👋 Nice to meet you, Sahil! I'll remember your name.

You: What is my name?
Bot: 🧠 Your name is Sahil! I remembered. 😊

You: Tell me about Python
Bot: 🐍 Python is a versatile, beginner-friendly language great for AI...

You: I feel stressed
Bot: 😰 Feeling stressed is tough. Try the 4-7-8 breathing technique...

You: Hindi mode
Bot: 🇮🇳 Hindi mode activated! नमस्ते! मैं Smart AI Assistant हूँ।
```

---

## 🔮 Future Improvements

1. **NLP Integration** — Replace keyword matching with spaCy / NLTK lemmatisation for smarter understanding
2. **Transformer Backend** — Plug in a local LLM (e.g. Ollama + LLaMA 3) for open-ended Q&A
3. **Online Sync** — Replace SQLite with PostgreSQL + cloud backup
4. **REST API** — Expose the chatbot as a FastAPI service for mobile/web clients
5. **Authentication** — Add bcrypt hashing for stored passwords
6. **Plugin System** — Allow third-party knowledge packs to be dropped in as JSON
7. **Multi-User Live Chat** — WebSocket-based group chat with bot moderation
8. **Conversation Memory** — Persist session context across logins using embeddings

---

## 🎤 Interview Explanation

> "Smart AI Assistant is a full-stack Python desktop application that demonstrates my ability to build modular, production-quality software. It combines five core classes — ChatBot (rule-based NLP), DatabaseManager (SQLite persistence), AnalyticsManager (usage telemetry), VoiceAssistant (audio I/O), and GUIManager (Tkinter UI) — following the Single Responsibility Principle. The chatbot uses keyword matching and a curated knowledge dictionary to handle 200+ intents across topics like Python, Machine Learning, DSA, and career guidance. Session memory lets it recall the user's name mid-conversation. Every interaction is persisted to SQLite with timestamps, enabling exportable PDF chat logs and a live analytics dashboard. I chose rule-based logic deliberately for transparency and predictability — it's easy to add new intents and audit decision paths, which is critical for production chatbots in regulated domains."

---

## 📄 License

MIT — free to use for learning and internship portfolios.
