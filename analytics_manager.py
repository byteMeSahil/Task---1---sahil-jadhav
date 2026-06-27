"""
analytics_manager.py
=====================
Tracks and reports chatbot usage analytics.

Author : Smart AI Assistant Project
"""

from datetime import datetime


class AnalyticsManager:
    """
    Wraps DatabaseManager to provide higher-level analytics logging
    and formatted reporting for the dashboard.
    """

    def __init__(self, db_manager):
        """
        Args:
            db_manager: An initialised DatabaseManager instance.
        """
        self.db = db_manager

    # ── Logging helpers ───────────────────────

    def log_login(self, username: str):
        """Record a user login event."""
        self.db.log_event("login", f"User logged in", username)

    def log_message(self, username: str, message: str):
        """Record that a user sent a message."""
        self.db.log_event("message", message[:120], username)  # cap at 120 chars

    def log_command(self, username: str, command: str):
        """Record usage of a special command (e.g. 'clear', 'export')."""
        self.db.log_event("command", command, username)

    def log_language_switch(self, username: str, language: str):
        """Record a language switch event."""
        self.db.log_event("language_switch", language, username)

    # ── Reporting ─────────────────────────────

    def get_dashboard_data(self) -> dict:
        """
        Aggregate raw analytics into a structured dict for the GUI dashboard.

        Returns:
            dict with keys: total_messages, total_users,
                            top_questions, command_counts, generated_at
        """
        summary = self.db.get_analytics_summary()
        summary["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return summary

    def format_dashboard_text(self) -> str:
        """
        Build a human-readable analytics report string.
        Used by the GUI analytics window.
        """
        data = self.get_dashboard_data()

        lines = [
            "=" * 50,
            "   📊  SMART AI ASSISTANT — ANALYTICS DASHBOARD",
            "=" * 50,
            f"  Generated : {data['generated_at']}",
            "",
            f"  💬 Total Messages   : {data['total_messages']}",
            f"  👤 Total Users      : {data['total_users']}",
            "",
            "  🔥 Top Asked Questions:",
        ]

        if data["top_questions"]:
            for i, (q, cnt) in enumerate(data["top_questions"], 1):
                q_short = q[:45] + "…" if len(q) > 45 else q
                lines.append(f"    {i}. {q_short!r}  ({cnt}×)")
        else:
            lines.append("    No questions yet.")

        lines += ["", "  ⌨️  Top Commands Used:"]
        if data["command_counts"]:
            for cmd, cnt in data["command_counts"]:
                lines.append(f"    • {cmd}  ({cnt}×)")
        else:
            lines.append("    No commands recorded yet.")

        lines.append("=" * 50)
        return "\n".join(lines)
