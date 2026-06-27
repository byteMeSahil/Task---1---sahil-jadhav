"""
gui_manager.py
===============
Full Tkinter GUI for Smart AI Assistant.
Includes: Login/Register, Chat Window, Admin Panel,
          Analytics Dashboard, History Viewer, Settings.

Author : Smart AI Assistant Project
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import threading
from datetime import datetime

from src.chatbot            import ChatBot
from src.database_manager   import DatabaseManager
from src.analytics_manager  import AnalyticsManager
from src.voice_assistant    import VoiceAssistant
from src.export_utils       import export_chat_to_pdf


# ─────────────────────────────────────────────
#  Theme constants
# ─────────────────────────────────────────────
DARK = {
    "bg":        "#0f0f1a",
    "sidebar":   "#1a1a2e",
    "card":      "#16213e",
    "accent":    "#6C63FF",
    "accent2":   "#00d2ff",
    "text":      "#e0e0e0",
    "dim":       "#888aaa",
    "user_msg":  "#6C63FF",
    "bot_msg":   "#00d2ff",
    "entry_bg":  "#1a1a2e",
    "btn":       "#6C63FF",
    "btn_hover": "#574fd6",
    "success":   "#4CAF50",
    "danger":    "#ef5350",
    "warning":   "#FFC107",
}

LIGHT = {
    "bg":        "#f0f2f5",
    "sidebar":   "#ffffff",
    "card":      "#ffffff",
    "accent":    "#6C63FF",
    "accent2":   "#0066cc",
    "text":      "#1a1a2e",
    "dim":       "#555577",
    "user_msg":  "#6C63FF",
    "bot_msg":   "#0066cc",
    "entry_bg":  "#ffffff",
    "btn":       "#6C63FF",
    "btn_hover": "#574fd6",
    "success":   "#388E3C",
    "danger":    "#c62828",
    "warning":   "#F57F17",
}

FONTS = {
    "title":   ("Segoe UI", 16, "bold"),
    "heading": ("Segoe UI", 12, "bold"),
    "body":    ("Segoe UI", 10),
    "chat":    ("Consolas", 10),
    "small":   ("Segoe UI", 8),
}


# ─────────────────────────────────────────────
#  GUIManager Class
# ─────────────────────────────────────────────
class GUIManager:
    """
    Orchestrates the entire GUI lifecycle.
    Initialises all service objects and builds every window.
    """

    def __init__(self):
        # ── Services ──────────────────────────
        self.db        = DatabaseManager()
        self.chatbot   = ChatBot(db_manager=self.db)
        self.analytics = AnalyticsManager(self.db)
        self.voice     = VoiceAssistant()

        # ── App state ─────────────────────────
        self.current_user = None
        self.dark_mode    = True
        self.theme        = DARK

        # ── Root window ───────────────────────
        self.root = tk.Tk()
        self.root.title("Smart AI Assistant")
        self.root.geometry("960x680")
        self.root.minsize(800, 560)
        self.root.configure(bg=self.theme["bg"])

        # Centre window on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - 960) // 2
        y = (self.root.winfo_screenheight() - 680) // 2
        self.root.geometry(f"+{x}+{y}")

        # ── Kick off with login ────────────────
        self._build_login_window()
        self.root.mainloop()

    # ═══════════════════════════════════════════
    #  LOGIN / REGISTER WINDOW
    # ═══════════════════════════════════════════

    def _build_login_window(self):
        """Create the login/register screen."""
        self._clear_root()
        T = self.theme

        # ── Left decorative panel ─────────────
        left = tk.Frame(self.root, bg=T["accent"], width=320)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="🤖", font=("Segoe UI", 52),
                 bg=T["accent"], fg="white").pack(pady=(80, 10))
        tk.Label(left, text="Smart AI\nAssistant",
                 font=("Segoe UI", 22, "bold"),
                 bg=T["accent"], fg="white", justify="center").pack()
        tk.Label(left, text="Your intelligent companion\nfor learning & growth",
                 font=FONTS["body"], bg=T["accent"], fg="#d0cfff",
                 justify="center").pack(pady=(10, 0))

        # Version tag at bottom
        tk.Label(left, text="v1.0 | Built with Python + Tkinter",
                 font=FONTS["small"], bg=T["accent"],
                 fg="#c0bfff").pack(side="bottom", pady=12)

        # ── Right form panel ──────────────────
        right = tk.Frame(self.root, bg=T["bg"])
        right.pack(side="right", fill="both", expand=True)

        form = tk.Frame(right, bg=T["bg"])
        form.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(form, text="Welcome Back 👋",
                 font=FONTS["title"], bg=T["bg"], fg=T["text"]).grid(
                 row=0, column=0, columnspan=2, pady=(0, 4))
        tk.Label(form, text="Sign in to your account",
                 font=FONTS["body"], bg=T["bg"], fg=T["dim"]).grid(
                 row=1, column=0, columnspan=2, pady=(0, 24))

        # Username
        tk.Label(form, text="Username", font=FONTS["body"],
                 bg=T["bg"], fg=T["dim"]).grid(row=2, column=0, sticky="w")
        self._username_var = tk.StringVar()
        self._make_entry(form, self._username_var).grid(
            row=3, column=0, columnspan=2, pady=(2, 14), ipady=6)

        # Password
        tk.Label(form, text="Password", font=FONTS["body"],
                 bg=T["bg"], fg=T["dim"]).grid(row=4, column=0, sticky="w")
        self._password_var = tk.StringVar()
        self._make_entry(form, self._password_var, show="●").grid(
            row=5, column=0, columnspan=2, pady=(2, 20), ipady=6)

        # Buttons
        self._make_button(form, "Sign In", self._login,
                          bg=T["accent"]).grid(
                          row=6, column=0, columnspan=2, sticky="ew", ipady=6)
        tk.Label(form, text="Don't have an account?",
                 font=FONTS["small"], bg=T["bg"], fg=T["dim"]).grid(
                 row=7, columnspan=2, pady=(12, 2))
        self._make_button(form, "Register", self._register,
                          bg=T["card"]).grid(
                          row=8, column=0, columnspan=2, sticky="ew", ipady=4)

        # Status label
        self._login_status = tk.Label(form, text="", font=FONTS["small"],
                                      bg=T["bg"], fg=T["danger"])
        self._login_status.grid(row=9, columnspan=2, pady=(8, 0))

        # Dark mode toggle
        tk.Button(right, text="☀ / ☾", font=FONTS["small"],
                  bg=T["card"], fg=T["dim"], bd=0, cursor="hand2",
                  command=self._toggle_theme).place(relx=1.0, rely=0.0,
                                                    anchor="ne", x=-12, y=8)

        # Bind Enter key
        self.root.bind("<Return>", lambda e: self._login())

    def _login(self):
        u = self._username_var.get().strip()
        p = self._password_var.get().strip()
        if not u or not p:
            self._login_status.config(text="Please fill in both fields.")
            return
        if self.db.validate_login(u, p):
            self.current_user = u
            self.analytics.log_login(u)
            self.chatbot.reset_session()
            self._build_main_window()
        else:
            self._login_status.config(text="❌ Invalid credentials. Try again.")

    def _register(self):
        u = self._username_var.get().strip()
        p = self._password_var.get().strip()
        if len(u) < 3:
            self._login_status.config(text="Username must be ≥ 3 characters.")
            return
        if len(p) < 4:
            self._login_status.config(text="Password must be ≥ 4 characters.")
            return
        if self.db.register_user(u, p):
            self._login_status.config(
                text="✅ Registered! You can now sign in.", fg=self.theme["success"])
        else:
            self._login_status.config(text="Username already taken. Choose another.")

    # ═══════════════════════════════════════════
    #  MAIN WINDOW (sidebar + chat area)
    # ═══════════════════════════════════════════

    def _build_main_window(self):
        """Build the primary application window after login."""
        self._clear_root()
        T = self.theme

        # ── Sidebar ───────────────────────────
        sidebar = tk.Frame(self.root, bg=T["sidebar"], width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo + user
        tk.Label(sidebar, text="🤖 AI Chat",
                 font=FONTS["heading"], bg=T["sidebar"],
                 fg=T["accent"]).pack(pady=(20, 4))
        tk.Label(sidebar, text=f"👤 {self.current_user}",
                 font=FONTS["body"], bg=T["sidebar"],
                 fg=T["dim"]).pack(pady=(0, 20))

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=12)

        # Nav buttons
        nav_items = [
            ("💬  Chat",       self._show_chat),
            ("📜  History",    self._show_history),
            ("📊  Analytics",  self._show_analytics),
            ("🛠   Admin Panel",self._show_admin),
            ("⚙️   Settings",  self._show_settings),
        ]
        for label, cmd in nav_items:
            btn = tk.Button(sidebar, text=label, font=FONTS["body"],
                            bg=T["sidebar"], fg=T["text"],
                            activebackground=T["accent"],
                            activeforeground="white",
                            bd=0, padx=16, pady=10,
                            cursor="hand2", anchor="w",
                            command=cmd)
            btn.pack(fill="x")

        # Voice toggle
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=12, pady=8)
        self._voice_lbl = tk.Label(sidebar, text=self.voice.get_status_label(),
                                   font=FONTS["small"], bg=T["sidebar"], fg=T["dim"],
                                   wraplength=180)
        self._voice_lbl.pack(padx=8)
        self._make_button(sidebar, "Toggle Voice",
                          self._toggle_voice, bg=T["card"]).pack(
                          fill="x", padx=12, pady=4)

        # Logout
        self._make_button(sidebar, "🚪 Logout",
                          self._logout, bg=T["danger"]).pack(
                          side="bottom", fill="x", padx=12, pady=12)

        # ── Content area ──────────────────────
        self.content_frame = tk.Frame(self.root, bg=T["bg"])
        self.content_frame.pack(side="right", fill="both", expand=True)

        self._show_chat()   # default view

    # ═══════════════════════════════════════════
    #  CHAT PANEL
    # ═══════════════════════════════════════════

    def _show_chat(self):
        self._clear_content()
        T = self.theme

        # ── Top bar ───────────────────────────
        topbar = tk.Frame(self.content_frame, bg=T["card"], height=50)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        tk.Label(topbar, text="💬  Live Chat",
                 font=FONTS["heading"], bg=T["card"],
                 fg=T["text"]).pack(side="left", padx=16, pady=12)

        # Buttons row (right side)
        for txt, cmd in [("🗑 Clear", self._clear_chat),
                         ("📥 Export", self._export_chat)]:
            tk.Button(topbar, text=txt, font=FONTS["small"],
                      bg=T["btn"], fg="white", bd=0, padx=10,
                      cursor="hand2", command=cmd).pack(
                      side="right", padx=4, pady=10)

        # ── Chat transcript area ───────────────
        chat_frame = tk.Frame(self.content_frame, bg=T["bg"])
        chat_frame.pack(fill="both", expand=True, padx=10, pady=(6, 0))

        self.chat_area = scrolledtext.ScrolledText(
            chat_frame,
            font=FONTS["chat"], wrap="word",
            bg=T["card"], fg=T["text"],
            insertbackground=T["text"],
            bd=0, padx=12, pady=10,
            state="disabled",
        )
        self.chat_area.pack(fill="both", expand=True)

        # Colour tags for message styling
        self.chat_area.tag_configure("user",      foreground=T["user_msg"], font=("Segoe UI", 10, "bold"))
        self.chat_area.tag_configure("bot",       foreground=T["bot_msg"],  font=("Segoe UI", 10))
        self.chat_area.tag_configure("timestamp", foreground=T["dim"],      font=("Segoe UI", 8))
        self.chat_area.tag_configure("divider",   foreground=T["dim"])

        # ── Input bar ─────────────────────────
        input_frame = tk.Frame(self.content_frame, bg=T["card"], pady=8)
        input_frame.pack(fill="x", padx=10, pady=6)

        self.user_input = tk.Entry(
            input_frame, font=FONTS["body"],
            bg=T["entry_bg"], fg=T["text"],
            insertbackground=T["text"],
            relief="flat", bd=8,
        )
        self.user_input.pack(side="left", fill="x", expand=True, padx=(8, 6))

        self._make_button(input_frame, "🎙", self._voice_input,
                          bg=T["card"]).pack(side="left", padx=(0, 4))
        self._make_button(input_frame, "Send ➤", self._send_message,
                          bg=T["accent"]).pack(side="right", padx=8, ipady=4)

        self.user_input.bind("<Return>", lambda e: self._send_message())
        self.user_input.focus()

        # ── Status bar ────────────────────────
        self.status_var = tk.StringVar(value="Ready — type a message and press Enter")
        tk.Label(self.content_frame, textvariable=self.status_var,
                 font=FONTS["small"], bg=T["bg"], fg=T["dim"],
                 anchor="w").pack(fill="x", padx=14, pady=(0, 4))

        # Welcome message from bot
        self._append_bot(
            f"Hello, {self.current_user}! 👋 I'm your Smart AI Assistant. "
            "Ask me about Python, Machine Learning, career tips, or just say hi! "
            "Type 'help' to see everything I can do. 😊"
        )

    def _send_message(self):
        msg = self.user_input.get().strip()
        if not msg:
            return
        self.user_input.delete(0, "end")

        # Show user bubble
        self._append_user(msg)

        # Get & show bot reply in a thread so UI stays responsive
        def _respond():
            self.status_var.set("🤖 Thinking…")
            reply = self.chatbot.get_response(msg)
            self.db.save_chat(self.current_user, msg, reply)
            self.analytics.log_message(self.current_user, msg)
            self._append_bot(reply)
            self.voice.speak(reply)
            self.status_var.set("Ready — type a message and press Enter")

        threading.Thread(target=_respond, daemon=True).start()

    def _append_user(self, msg: str):
        self.chat_area.configure(state="normal")
        ts = datetime.now().strftime("%H:%M")
        self.chat_area.insert("end", f"\n[{ts}]  You\n", "timestamp")
        self.chat_area.insert("end", f"{msg}\n", "user")
        self.chat_area.configure(state="disabled")
        self.chat_area.see("end")

    def _append_bot(self, msg: str):
        self.chat_area.configure(state="normal")
        ts = datetime.now().strftime("%H:%M")
        self.chat_area.insert("end", f"\n[{ts}]  🤖 Assistant\n", "timestamp")
        # Render **bold** markers as plain text (Tkinter can't do bold inline easily)
        clean = msg.replace("**", "")
        self.chat_area.insert("end", f"{clean}\n", "bot")
        self.chat_area.insert("end", "─" * 60 + "\n", "divider")
        self.chat_area.configure(state="disabled")
        self.chat_area.see("end")

    def _clear_chat(self):
        self.chat_area.configure(state="normal")
        self.chat_area.delete("1.0", "end")
        self.chat_area.configure(state="disabled")
        self.analytics.log_command(self.current_user, "clear_chat")

    def _export_chat(self):
        history = self.db.get_chat_history(self.current_user)
        path = export_chat_to_pdf(history, self.current_user)
        messagebox.showinfo("Export Complete", f"Saved to:\n{path}")
        self.analytics.log_command(self.current_user, "export_pdf")

    def _voice_input(self):
        if not self.voice.is_available:
            messagebox.showwarning("Voice Unavailable",
                                   "Install SpeechRecognition & pyttsx3 to use voice input.")
            return
        self.status_var.set("🎙 Listening…")
        def _listen():
            text = self.voice.listen()
            if text:
                self.user_input.insert("end", text)
                self.status_var.set(f"Heard: {text}")
            else:
                self.status_var.set("Couldn't hear anything. Try again.")
        threading.Thread(target=_listen, daemon=True).start()

    # ═══════════════════════════════════════════
    #  HISTORY PANEL
    # ═══════════════════════════════════════════

    def _show_history(self):
        self._clear_content()
        T = self.theme

        tk.Label(self.content_frame, text="📜  Chat History",
                 font=FONTS["title"], bg=T["bg"], fg=T["text"]).pack(
                 pady=(16, 4), padx=16, anchor="w")

        # Search bar
        search_frame = tk.Frame(self.content_frame, bg=T["bg"])
        search_frame.pack(fill="x", padx=16, pady=(0, 8))
        self._hist_search = tk.StringVar()
        self._hist_search.trace("w", lambda *a: self._refresh_history())
        tk.Entry(search_frame, textvariable=self._hist_search,
                 font=FONTS["body"], bg=T["entry_bg"], fg=T["text"],
                 relief="flat", bd=6).pack(side="left", fill="x", expand=True)
        tk.Label(search_frame, text="🔍 Search",
                 font=FONTS["small"], bg=T["bg"], fg=T["dim"]).pack(side="left", padx=6)

        # Treeview
        cols = ("Time", "You said", "Bot replied")
        self.hist_tree = ttk.Treeview(self.content_frame, columns=cols,
                                      show="headings", height=22)
        for col in cols:
            self.hist_tree.heading(col, text=col)
        self.hist_tree.column("Time",       width=130, anchor="center")
        self.hist_tree.column("You said",   width=280)
        self.hist_tree.column("Bot replied",width=380)
        self.hist_tree.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        scrollbar = ttk.Scrollbar(self.content_frame,
                                  command=self.hist_tree.yview)
        self.hist_tree.configure(yscrollcommand=scrollbar.set)

        self._refresh_history()

    def _refresh_history(self):
        query = getattr(self, "_hist_search",
                        tk.StringVar()).get().lower().strip()
        history = self.db.get_chat_history(self.current_user)
        self.hist_tree.delete(*self.hist_tree.get_children())
        for row in history:
            u = row["user_msg"]
            b = row["bot_reply"][:80] + ("…" if len(row["bot_reply"]) > 80 else "")
            if query and query not in u.lower() and query not in b.lower():
                continue
            self.hist_tree.insert("", "end",
                                  values=(row["timestamp"][:16], u, b))

    # ═══════════════════════════════════════════
    #  ANALYTICS PANEL
    # ═══════════════════════════════════════════

    def _show_analytics(self):
        self._clear_content()
        T = self.theme

        tk.Label(self.content_frame, text="📊  Analytics Dashboard",
                 font=FONTS["title"], bg=T["bg"], fg=T["text"]).pack(
                 pady=(16, 12), padx=16, anchor="w")

        data = self.analytics.get_dashboard_data()

        # ── KPI cards row ─────────────────────
        cards_frame = tk.Frame(self.content_frame, bg=T["bg"])
        cards_frame.pack(fill="x", padx=16, pady=(0, 14))

        kpis = [
            ("💬", "Messages",  str(data["total_messages"]),  T["accent"]),
            ("👤", "Users",     str(data["total_users"]),     T["accent2"]),
            ("📖", "FAQs",      str(len(self.db.get_all_faqs())), T["success"]),
        ]
        for icon, label, value, color in kpis:
            card = tk.Frame(cards_frame, bg=T["card"],
                            relief="flat", padx=20, pady=14)
            card.pack(side="left", padx=6)
            tk.Label(card, text=icon,  font=("Segoe UI", 24), bg=T["card"], fg=color).pack()
            tk.Label(card, text=value, font=("Segoe UI", 20, "bold"), bg=T["card"], fg=color).pack()
            tk.Label(card, text=label, font=FONTS["small"], bg=T["card"], fg=T["dim"]).pack()

        # ── Full report text ──────────────────
        report_box = scrolledtext.ScrolledText(
            self.content_frame, font=FONTS["chat"], wrap="word",
            bg=T["card"], fg=T["text"], bd=0, padx=12, pady=10, height=18)
        report_box.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        report_box.insert("end", self.analytics.format_dashboard_text())
        report_box.configure(state="disabled")

        self._make_button(self.content_frame, "🔄 Refresh",
                          self._show_analytics, bg=T["accent"]).pack(
                          pady=6, padx=16, anchor="e")

    # ═══════════════════════════════════════════
    #  ADMIN PANEL
    # ═══════════════════════════════════════════

    def _show_admin(self):
        self._clear_content()
        T = self.theme

        tk.Label(self.content_frame, text="🛠  Admin Panel — FAQ Manager",
                 font=FONTS["title"], bg=T["bg"], fg=T["text"]).pack(
                 pady=(16, 4), padx=16, anchor="w")

        # ── FAQ Treeview ─────────────────────
        cols = ("ID", "Category", "Question", "Answer")
        self.faq_tree = ttk.Treeview(self.content_frame, columns=cols,
                                     show="headings", height=18)
        self.faq_tree.heading("ID",       text="ID")
        self.faq_tree.heading("Category", text="Category")
        self.faq_tree.heading("Question", text="Question")
        self.faq_tree.heading("Answer",   text="Answer")
        self.faq_tree.column("ID",       width=40,  anchor="center")
        self.faq_tree.column("Category", width=110, anchor="center")
        self.faq_tree.column("Question", width=280)
        self.faq_tree.column("Answer",   width=360)
        self.faq_tree.pack(fill="both", expand=True, padx=16, pady=(4, 6))

        self._refresh_faqs()

        # ── Action buttons ────────────────────
        btn_row = tk.Frame(self.content_frame, bg=T["bg"])
        btn_row.pack(fill="x", padx=16, pady=(0, 10))

        for txt, cmd, color in [
            ("➕ Add FAQ",    self._add_faq_dialog,    T["success"]),
            ("✏️ Edit FAQ",   self._edit_faq_dialog,   T["warning"]),
            ("🗑 Delete FAQ", self._delete_faq,         T["danger"]),
            ("🔄 Refresh",    self._refresh_faqs,       T["accent"]),
        ]:
            self._make_button(btn_row, txt, cmd, bg=color).pack(
                side="left", padx=4, ipady=4)

    def _refresh_faqs(self):
        self.faq_tree.delete(*self.faq_tree.get_children())
        for faq in self.db.get_all_faqs():
            a_short = faq["answer"][:60] + "…" if len(faq["answer"]) > 60 else faq["answer"]
            self.faq_tree.insert("", "end", values=(
                faq["id"], faq["category"], faq["question"], a_short))

    def _add_faq_dialog(self):
        win = self._popup("Add New FAQ", 500, 320)
        T   = self.theme

        fields = {}
        for row, (label, key) in enumerate([
            ("Question",  "q"),
            ("Answer",    "a"),
            ("Category",  "c"),
        ]):
            tk.Label(win, text=label, font=FONTS["body"],
                     bg=T["bg"], fg=T["text"]).grid(
                     row=row*2, column=0, padx=16, pady=(10, 2), sticky="w")
            e = tk.Entry(win, font=FONTS["body"], bg=T["entry_bg"],
                         fg=T["text"], relief="flat", bd=6, width=46)
            e.grid(row=row*2+1, column=0, padx=16, ipady=4)
            fields[key] = e

        fields["c"].insert(0, "General")

        def _save():
            q = fields["q"].get().strip()
            a = fields["a"].get().strip()
            c = fields["c"].get().strip() or "General"
            if not q or not a:
                messagebox.showwarning("Missing", "Question and Answer required.", parent=win)
                return
            if self.db.add_faq(q, a, c, self.current_user):
                messagebox.showinfo("Saved", "FAQ added!", parent=win)
                win.destroy()
                self._refresh_faqs()

        self._make_button(win, "Save", _save, bg=T["success"]).grid(
            row=7, column=0, pady=14, padx=16, sticky="ew")

    def _edit_faq_dialog(self):
        sel = self.faq_tree.selection()
        if not sel:
            messagebox.showinfo("Select a FAQ", "Click on a row first.")
            return
        faq_id = self.faq_tree.item(sel[0])["values"][0]
        faqs   = {f["id"]: f for f in self.db.get_all_faqs()}
        faq    = faqs.get(int(faq_id))
        if not faq:
            return

        win = self._popup("Edit FAQ", 500, 320)
        T   = self.theme

        entries = {}
        for row, (label, key, default) in enumerate([
            ("Question", "q", faq["question"]),
            ("Answer",   "a", faq["answer"]),
            ("Category", "c", faq["category"]),
        ]):
            tk.Label(win, text=label, font=FONTS["body"],
                     bg=T["bg"], fg=T["text"]).grid(
                     row=row*2, column=0, padx=16, pady=(10, 2), sticky="w")
            e = tk.Entry(win, font=FONTS["body"], bg=T["entry_bg"],
                         fg=T["text"], relief="flat", bd=6, width=46)
            e.insert(0, default)
            e.grid(row=row*2+1, column=0, padx=16, ipady=4)
            entries[key] = e

        def _update():
            self.db.update_faq(faq["id"],
                               entries["q"].get().strip(),
                               entries["a"].get().strip(),
                               entries["c"].get().strip())
            messagebox.showinfo("Updated", "FAQ updated!", parent=win)
            win.destroy()
            self._refresh_faqs()

        self._make_button(win, "Update", _update, bg=T["warning"]).grid(
            row=7, column=0, pady=14, padx=16, sticky="ew")

    def _delete_faq(self):
        sel = self.faq_tree.selection()
        if not sel:
            messagebox.showinfo("Select a FAQ", "Click on a row first.")
            return
        faq_id = self.faq_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Delete", f"Delete FAQ #{faq_id}?"):
            self.db.delete_faq(int(faq_id))
            self._refresh_faqs()

    # ═══════════════════════════════════════════
    #  SETTINGS PANEL
    # ═══════════════════════════════════════════

    def _show_settings(self):
        self._clear_content()
        T = self.theme

        tk.Label(self.content_frame, text="⚙️  Settings",
                 font=FONTS["title"], bg=T["bg"], fg=T["text"]).pack(
                 pady=(16, 20), padx=16, anchor="w")

        card = tk.Frame(self.content_frame, bg=T["card"], padx=24, pady=20)
        card.pack(padx=16, fill="x")

        # Dark mode
        tk.Label(card, text="🎨 Appearance",
                 font=FONTS["heading"], bg=T["card"], fg=T["text"]).grid(
                 row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
        tk.Label(card, text="Dark Mode",
                 font=FONTS["body"], bg=T["card"], fg=T["dim"]).grid(
                 row=1, column=0, sticky="w")
        self._make_button(card, "Toggle Dark/Light Mode",
                          self._toggle_theme, bg=T["accent"]).grid(
                          row=1, column=1, padx=12)

        ttk.Separator(card, orient="horizontal").grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=14)

        # Language
        tk.Label(card, text="🌐 Language",
                 font=FONTS["heading"], bg=T["card"], fg=T["text"]).grid(
                 row=3, column=0, columnspan=2, sticky="w", pady=(0, 8))
        for lang, code in [("English", "en"), ("Hindi", "hi"), ("Marathi", "mr")]:
            self._make_button(card, lang,
                              lambda c=code: self._set_language(c),
                              bg=T["card"]).grid(row=4, column=0, padx=4)

        ttk.Separator(card, orient="horizontal").grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=14)

        # Voice
        tk.Label(card, text="🎙️ Voice Assistant",
                 font=FONTS["heading"], bg=T["card"], fg=T["text"]).grid(
                 row=6, column=0, columnspan=2, sticky="w", pady=(0, 8))
        tk.Label(card, text=self.voice.get_status_label(),
                 font=FONTS["body"], bg=T["card"], fg=T["dim"]).grid(
                 row=7, column=0, sticky="w")
        self._make_button(card, "Toggle Voice",
                          self._toggle_voice, bg=T["card"]).grid(row=7, column=1, padx=12)

        # ── Help section ──────────────────────
        help_card = tk.Frame(self.content_frame, bg=T["card"], padx=24, pady=16)
        help_card.pack(padx=16, fill="x", pady=(14, 0))
        tk.Label(help_card, text="❓ Quick Help",
                 font=FONTS["heading"], bg=T["card"], fg=T["text"]).pack(anchor="w")
        help_text = (
            "• Type 'help' in chat to see all commands\n"
            "• Say 'My name is [name]' for the bot to remember you\n"
            "• Switch language: say 'Hindi mode' or 'Marathi mode'\n"
            "• Export chat to PDF via the Export button in chat\n"
            "• Admin panel lets you manage FAQs\n"
            "• Analytics shows usage stats"
        )
        tk.Label(help_card, text=help_text, font=FONTS["body"],
                 bg=T["card"], fg=T["dim"],
                 justify="left").pack(anchor="w", pady=(6, 0))

    def _set_language(self, code: str):
        self.chatbot.language = code
        messagebox.showinfo("Language", f"Language set to: {code.upper()}")

    # ═══════════════════════════════════════════
    #  Shared utilities
    # ═══════════════════════════════════════════

    def _make_button(self, parent, text, command, bg=None) -> tk.Button:
        T   = self.theme
        bg  = bg or T["btn"]
        # Choose fg based on background luminance (simple heuristic)
        fg  = "white"
        return tk.Button(parent, text=text, command=command,
                         font=FONTS["body"], bg=bg, fg=fg,
                         activebackground=T["btn_hover"],
                         activeforeground="white",
                         relief="flat", bd=0, padx=14,
                         cursor="hand2")

    def _make_entry(self, parent, var, show=None) -> tk.Entry:
        T = self.theme
        kw = dict(textvariable=var, font=FONTS["body"],
                  bg=T["entry_bg"], fg=T["text"],
                  insertbackground=T["text"],
                  relief="flat", bd=8, width=28)
        if show:
            kw["show"] = show
        return tk.Entry(parent, **kw)

    def _popup(self, title: str, w: int = 400, h: int = 300) -> tk.Toplevel:
        """Create a styled popup window."""
        T   = self.theme
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry(f"{w}x{h}")
        win.configure(bg=T["bg"])
        win.grab_set()
        return win

    def _clear_root(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _clear_content(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme     = DARK if self.dark_mode else LIGHT
        # Rebuild the current main window to apply new colours
        if self.current_user:
            self._build_main_window()
        else:
            self._build_login_window()

    def _toggle_voice(self):
        new_state = self.voice.toggle_voice_mode()
        msg = "Voice mode ON 🎙️" if new_state else "Voice mode OFF 🔇"
        if hasattr(self, "_voice_lbl"):
            self._voice_lbl.config(text=self.voice.get_status_label())
        if not self.voice.is_available:
            messagebox.showwarning("Voice Unavailable",
                                   "Install SpeechRecognition & pyttsx3 first.")

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.current_user = None
            self.chatbot.reset_session()
            self._build_login_window()
