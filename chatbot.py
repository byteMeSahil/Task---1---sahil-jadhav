"""
chatbot.py
===========
Core rule-based AI logic for Smart AI Assistant.
Uses keyword matching, dictionaries, and contextual memory to respond.

Author : Smart AI Assistant Project
"""

import re
from datetime import datetime


# ─────────────────────────────────────────────
#  Knowledge Base (constant dictionaries)
# ─────────────────────────────────────────────

KNOWLEDGE_BASE = {
    # ── Python ────────────────────────────────
    "python": (
        "🐍 Python is a versatile, beginner-friendly language great for AI, "
        "web dev, automation, and data science. Key libs: NumPy, Pandas, "
        "Flask, Django, TensorFlow. Start at python.org!"
    ),
    "python features": (
        "Python features: ✅ Easy syntax  ✅ Dynamic typing  ✅ Huge stdlib  "
        "✅ Cross-platform  ✅ OOP + functional  ✅ Strong community"
    ),

    # ── C++ ───────────────────────────────────
    "c++": (
        "⚙️ C++ is a high-performance systems language used in game dev, "
        "embedded systems, and competitive programming. It adds OOP on top of C."
    ),
    "c plus plus": (
        "⚙️ C++ powers performance-critical software like game engines (Unreal), "
        "browsers (Chrome), and operating systems."
    ),

    # ── JavaScript ────────────────────────────
    "javascript": (
        "🌐 JavaScript is the language of the web. It runs in every browser, "
        "and with Node.js it runs server-side too. Frameworks: React, Vue, Angular."
    ),
    "js": (
        "🌐 JS tip: learn vanilla JS first, then pick a framework like React. "
        "Use MDN Web Docs as your reference."
    ),

    # ── Data Structures ───────────────────────
    "data structure": (
        "📦 Core data structures: Array, Linked List, Stack, Queue, "
        "Hash Map, Tree, Graph, Heap. Master these for coding interviews!"
    ),
    "dsa": (
        "💡 DSA Practice Plan: Arrays → Strings → Linked Lists → "
        "Stacks/Queues → Trees → Graphs → DP. Use LeetCode & GFG."
    ),

    # ── AI & Machine Learning ─────────────────
    "machine learning": (
        "🤖 ML is teaching computers to learn from data. "
        "Start with: Linear Regression → Classification → Clustering → Neural Networks. "
        "Tools: scikit-learn, TensorFlow, PyTorch."
    ),
    "artificial intelligence": (
        "🧠 AI simulates human intelligence. Branches: ML, Deep Learning, "
        "NLP, Computer Vision, Robotics. Python is the #1 language for AI."
    ),
    "deep learning": (
        "🧠 Deep Learning uses neural networks with many layers. "
        "Great for images, speech, and NLP. Frameworks: TensorFlow, Keras, PyTorch."
    ),

    # ── Career Guidance ───────────────────────
    "career": (
        "🚀 Career Tips: 1) Build real projects  2) Learn DSA  "
        "3) Contribute to open source  4) Network on LinkedIn  "
        "5) Do internships early  6) Prepare system design for senior roles."
    ),
    "job": (
        "💼 Job Search: Update your resume, apply on LinkedIn/Naukri/Indeed, "
        "prepare for behavioral + technical rounds, and follow up after interviews."
    ),
    "resume": (
        "📄 Resume Tips: Keep it 1 page, use action verbs, quantify achievements, "
        "tailor it per role, and always proofread!"
    ),

    # ── College FAQs ──────────────────────────
    "placement": (
        "🎓 Placement Prep: DSA (LeetCode), Core subjects (OS/DBMS/CN), "
        "Projects on GitHub, Mock interviews, Soft skills. Start 6 months early!"
    ),
    "college": (
        "🏫 College Advice: Balance academics + skills, join coding clubs, "
        "build projects, attend hackathons, network with seniors."
    ),
    "exam": (
        "📚 Exam Tips: Understand concepts > rote learning, practice past papers, "
        "study in focused 25-min blocks (Pomodoro), sleep well before exams."
    ),

    # ── Internship ────────────────────────────
    "internship": (
        "🏢 Internship Guide: Apply on Internshala/LinkedIn/AngelList, "
        "build a portfolio, write a strong cover letter, and be persistent!"
    ),
    "interview": (
        "🎤 Interview Tips: Research the company, practice STAR method for "
        "behaviorals, solve 2-3 LeetCode problems daily, ask good questions at the end."
    ),
}

# ── Greetings ─────────────────────────────────
GREETINGS = {"hi", "hello", "hey", "howdy", "hiya", "sup", "greetings", "namaste"}

# ── Farewells ─────────────────────────────────
FAREWELLS = {"bye", "goodbye", "exit", "quit", "see you", "later", "take care", "ciao"}

# ── Help triggers ─────────────────────────────
HELP_TRIGGERS = {
    "help",
    "assist",
    "support",
    "what can you do",
    "what can u do",
    "what can you help me with",
    "commands",
    "features",
}

# ── Sentiment keyword maps ────────────────────
SENTIMENT_MAP = {
    "happy": {
        "keywords": {"happy", "great", "awesome", "wonderful", "excited", "fantastic",
                     "amazing", "love", "joy", "blessed", "glad", "thrilled"},
        "response": "😊 That's wonderful to hear! Your positivity is contagious. Keep it up!",
    },
    "sad": {
        "keywords": {"sad", "unhappy", "depressed", "down", "miserable", "crying",
                     "upset", "heartbroken", "lonely", "hopeless"},
        "response": (
            "😢 I'm sorry you're feeling this way. Remember, tough times never last. "
            "Talk to someone you trust, and take it one step at a time. 💙"
        ),
    },
    "angry": {
        "keywords": {"angry", "mad", "furious", "annoyed", "frustrated", "irritated",
                     "rage", "hate", "awful", "terrible"},
        "response": (
            "😤 I can sense your frustration. Take a deep breath — it helps! "
            "Let me know how I can make things better for you."
        ),
    },
    "stressed": {
        "keywords": {"stressed", "stress", "overwhelmed", "pressure", "burnout",
                     "exhausted", "tired", "anxious", "worried", "panic"},
        "response": (
            "😰 Feeling stressed is tough. Try the 4-7-8 breathing technique: "
            "inhale 4s → hold 7s → exhale 8s. You've got this! 💪"
        ),
    },
    "confused": {
        "keywords": {"confused", "confusing", "don't understand", "unclear", "lost",
                     "puzzled", "baffled", "stuck"},
        "response": (
            "🤔 No worries — confusion is the first step to understanding! "
            "Ask me specifically what's unclear and I'll break it down."
        ),
    },
    "excited": {
        "keywords": {"excited", "thrilling", "cant wait", "can't wait", "pumped",
                     "hyped", "wow", "incredible", "unbelievable"},
        "response": "🎉 Your excitement is infectious! What are you pumped about? Tell me more!",
    },
}

# ── Multi-language support ────────────────────
LANGUAGE_RESPONSES = {
    "hi": {
        "greeting": "नमस्ते! मैं Smart AI Assistant हूँ। आपका नाम क्या है?",
        "unknown": "मुझे माफ करें, मैं यह नहीं समझा। कृपया दोबारा पूछें।",
    },
    "mr": {
        "greeting": "नमस्कार! मी Smart AI Assistant आहे. तुमचे नाव काय आहे?",
        "unknown": "मला माफ करा, मला हे समजले नाही. कृपया पुन्हा विचारा.",
    },
    "en": {
        "greeting": "Hello! I'm Smart AI Assistant. What's your name?",
        "unknown": "I'm not sure about that yet. Try asking about Python, ML, career tips, or say 'help'!",
    },
}


# ─────────────────────────────────────────────
#  ChatBot Class
# ─────────────────────────────────────────────
class ChatBot:
    """
    Rule-based chatbot with memory, sentiment detection,
    knowledge base lookup, and multi-language support.
    """

    def __init__(self, db_manager=None):
        """
        Args:
            db_manager: Instance of DatabaseManager (optional).
                        If provided, FAQs are fetched from DB on each query.
        """
        self.db_manager = db_manager
        self.language    = "en"          # current session language

        # ── Session memory ─────────────────────
        self.memory: dict = {
            "name":         None,
            "last_topic":   None,
            "msg_count":    0,
            "login_time":   datetime.now().strftime("%H:%M"),
        }

    # ═══════════════════════════════════════════
    #  Public API
    # ═══════════════════════════════════════════

    def get_response(self, user_input: str) -> str:
        """
        Main entry point. Returns the bot's reply for a given user input.

        Processing order:
          1. Empty input guard
          2. Farewell detection
          3. Language switch command
          4. Name extraction / recall
          5. Greeting detection
          6. Help request
          7. Sentiment analysis
          8. Knowledge base lookup
          9. DB FAQ lookup
         10. Fallback
        """
        if not user_input.strip():
            return "Please type something so I can help you! 😊"

        self.memory["msg_count"] += 1
        text = user_input.strip().lower()

        # 1 ─ Farewell ──────────────────────────
        if self._matches(text, FAREWELLS):
            name = self.memory["name"] or "friend"
            return f"👋 Goodbye, {name}! It was great chatting. Come back soon! 😊"

        # 2 ─ Language switch ────────────────────
        lang_response = self._handle_language_switch(text)
        if lang_response:
            return lang_response

        # 3 ─ Name extraction / recall ───────────
        name_response = self._handle_name(text, user_input)
        if name_response:
            return name_response

        # 4 ─ Greeting ───────────────────────────
        if self._matches(text, GREETINGS):
            return self._greeting_response()

        # 5 ─ Help ───────────────────────────────
        if self._matches(text, HELP_TRIGGERS):
            return self._help_text()

        # 6 ─ Calculator ─────────────────────────
        calc_response = self._handle_calculation(text)
        if calc_response:
            return calc_response

        # 7 ─ Sentiment analysis ─────────────────
        sentiment_response = self._detect_sentiment(text)
        if sentiment_response:
            return sentiment_response

        # 7 ─ Knowledge base ─────────────────────
        kb_response = self._search_knowledge_base(text)
        if kb_response:
            return kb_response

        # 8 ─ DB FAQ lookup ──────────────────────
        if self.db_manager:
            faq_response = self._search_db_faqs(text)
            if faq_response:
                return faq_response

        # 9 ─ Fallback ───────────────────────────
        return LANGUAGE_RESPONSES[self.language]["unknown"]

    # ═══════════════════════════════════════════
    #  Private helpers
    # ═══════════════════════════════════════════

    def _matches(self, text: str, word_set: set) -> bool:
        """
        Return True if any word in word_set appears as a whole word in text.
        Uses word-boundary splitting to avoid false positives like 'hi' in 'machine'.
        """
        text_words = set(text.split())
        # Single-word items: exact word match only
        single = {w for w in word_set if " " not in w}
        # Multi-word items: substring phrase match
        multi  = {w for w in word_set if " " in w}
        return bool(
            text_words.intersection(single) or
            any(phrase in text for phrase in multi)
        )

    def _greeting_response(self) -> str:
        """Build a contextual greeting."""
        hour = datetime.now().hour
        if   hour < 12:  tod = "Good morning"
        elif hour < 17:  tod = "Good afternoon"
        else:            tod = "Good evening"

        if self.memory["name"]:
            return f"😊 {tod}, {self.memory['name']}! How can I help you today?"
        return (
            f"😊 {tod}! I'm your Smart AI Assistant. "
            "What's your name? (Type: My name is ...)"
        )

    def _handle_name(self, text: str, raw: str) -> str | None:
        """Extract name from 'my name is X' or answer 'what is my name'."""
        # ── Name query ────────────────────────
        if "what is my name" in text or "what's my name" in text or "my name" == text:
            if self.memory["name"]:
                return f"🧠 Your name is **{self.memory['name']}**! I remembered. 😊"
            return "🤔 You haven't told me your name yet. Say: 'My name is [name]'"

        # ── Name introduction ─────────────────
        patterns = [
            r"my name is\s+([a-zA-Z]+)",
            r"i am\s+([a-zA-Z]+)",
            r"i'm\s+([a-zA-Z]+)",
            r"call me\s+([a-zA-Z]+)",
            r"this is\s+([a-zA-Z]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1).capitalize()
                self.memory["name"] = name
                return (
                    f"👋 Nice to meet you, **{name}**! I'll remember your name. "
                    "Ask me anything — Python, career tips, ML, and more!"
                )
        return None

    def _handle_language_switch(self, text: str) -> str | None:
        """Switch session language on command."""
        if "hindi" in text or "speak hindi" in text or "hindi mode" in text:
            self.language = "hi"
            return "🇮🇳 Hindi mode activated! " + LANGUAGE_RESPONSES["hi"]["greeting"]
        if "marathi" in text or "speak marathi" in text or "marathi mode" in text:
            self.language = "mr"
            return "🇮🇳 Marathi mode activated! " + LANGUAGE_RESPONSES["mr"]["greeting"]
        if "english" in text or "speak english" in text or "english mode" in text:
            self.language = "en"
            return "🇬🇧 Switched back to English! How can I help?"
        return None

    def _handle_calculation(self, text: str) -> str | None:
        """Handle simple arithmetic expressions such as '2 + 2' or '10/2'."""
        if not re.search(r"\d", text):
            return None

        expr = text
        for phrase in ["what is", "what's", "calculate", "compute", "solve"]:
            expr = expr.replace(phrase, "")

        expr = expr.strip().replace("?", "")
        expr = re.sub(r"\s+", "", expr)

        if not expr or any(ch not in "0123456789.+-*/()" for ch in expr):
            return None

        try:
            result = eval(expr, {"__builtins__": {}}, {})
        except Exception:
            return None

        if isinstance(result, (int, float)):
            return f"🧮 {expr} = {result}"
        return None

    def _detect_sentiment(self, text: str) -> str | None:
        """Return sentiment-specific reply if emotional keywords are found."""
        words = set(text.split())
        for sentiment, data in SENTIMENT_MAP.items():
            if words.intersection(data["keywords"]) or \
               any(kw in text for kw in data["keywords"]):
                return data["response"]
        return None

    def _search_knowledge_base(self, text: str) -> str | None:
        """Exact + partial keyword match against the KNOWLEDGE_BASE dict."""
        # Try exact phrase matches first (longest keys first = more specific)
        for key in sorted(KNOWLEDGE_BASE, key=len, reverse=True):
            if key in text:
                self.memory["last_topic"] = key
                return KNOWLEDGE_BASE[key]
        return None

    def _search_db_faqs(self, text: str) -> str | None:
        """Fuzzy search DB FAQs and return best match."""
        try:
            keywords = [w for w in text.split() if len(w) > 3]
            best_match = None
            best_score = 0
            for kw in keywords:
                results = self.db_manager.search_faqs(kw)
                for faq in results:
                    # Simple scoring: count keyword hits in question
                    score = sum(1 for w in keywords if w in faq["question"].lower())
                    if score > best_score:
                        best_score = score
                        best_match = faq
            if best_match and best_score > 0:
                return f"📖 **FAQ:** {best_match['answer']}"
        except Exception:
            pass
        return None

    def _help_text(self) -> str:
        """Return the help menu."""
        return (
            "🤖 **Smart AI Assistant — What I Can Do:**\n\n"
            "👋 **Greetings** — Say hi, hello, hey\n"
            "🧮 **Calculations** — Ask things like 'what is 2 + 2' or '10 / 2'\n"
            "📛 **Name Memory** — 'My name is [name]' | 'What is my name?'\n"
            "🐍 **Programming** — Ask about Python, C++, JavaScript\n"
            "📦 **DSA** — Ask about data structures, algorithms\n"
            "🤖 **AI & ML** — Machine learning, deep learning, AI\n"
            "💼 **Career** — Resume tips, job search, interviews\n"
            "🏢 **Internships** — How to get an internship\n"
            "🎓 **College** — Placement prep, exam tips\n"
            "😊 **Mood** — Tell me how you feel!\n"
            "🌐 **Language** — Say 'Hindi mode' or 'Marathi mode'\n"
            "👋 **Exit** — Say bye, exit, or quit\n\n"
            "Type anything and I'll do my best to help! 💡"
        )

    # ═══════════════════════════════════════════
    #  Session utilities
    # ═══════════════════════════════════════════

    def reset_session(self):
        """Clear session memory (used on logout or new session)."""
        self.memory = {
            "name":       None,
            "last_topic": None,
            "msg_count":  0,
            "login_time": datetime.now().strftime("%H:%M"),
        }
        self.language = "en"

    def get_memory(self) -> dict:
        """Return a copy of current session memory."""
        return dict(self.memory)
