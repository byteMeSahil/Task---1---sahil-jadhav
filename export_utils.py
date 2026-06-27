"""
export_utils.py
================
Utilities to export chat history to PDF using ReportLab.
Degrades gracefully when ReportLab is not installed.

Author : Smart AI Assistant Project
"""

import os
from datetime import datetime


def export_chat_to_pdf(history: list, username: str,
                       output_dir: str = "exports") -> str:
    """
    Export a user's chat history to a timestamped PDF file.

    Args:
        history    : List of dicts with keys user_msg, bot_reply, timestamp.
        username   : Name used in the filename + title.
        output_dir : Directory where the PDF is saved (created if missing).

    Returns:
        Full path to the created PDF, or an error message string.
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename  = f"{output_dir}/{username}_chat_{timestamp}.pdf"

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles   import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units    import cm
        from reportlab.lib          import colors
        from reportlab.platypus     import (
            SimpleDocTemplate, Paragraph, Spacer, HRFlowable
        )

        doc    = SimpleDocTemplate(filename, pagesize=A4,
                                   leftMargin=2*cm, rightMargin=2*cm,
                                   topMargin=2*cm,  bottomMargin=2*cm)
        styles = getSampleStyleSheet()

        # ── Custom styles ─────────────────────
        title_style = ParagraphStyle(
            "Title",
            parent    = styles["Heading1"],
            fontSize  = 18,
            textColor = colors.HexColor("#6C63FF"),
            spaceAfter= 10,
        )
        user_style = ParagraphStyle(
            "User",
            parent     = styles["Normal"],
            fontSize   = 10,
            textColor  = colors.HexColor("#1a1a2e"),
            leftIndent = 0,
            spaceAfter = 2,
        )
        bot_style = ParagraphStyle(
            "Bot",
            parent     = styles["Normal"],
            fontSize   = 10,
            textColor  = colors.HexColor("#6C63FF"),
            leftIndent = 20,
            spaceAfter = 8,
        )
        ts_style = ParagraphStyle(
            "TS",
            parent    = styles["Normal"],
            fontSize  = 8,
            textColor = colors.grey,
            spaceAfter= 0,
        )

        story = [
            Paragraph("🤖 Smart AI Assistant — Chat History", title_style),
            Paragraph(f"User: {username}  |  Exported: {timestamp}", ts_style),
            Spacer(1, 0.4*cm),
            HRFlowable(width="100%", thickness=1, color=colors.HexColor("#6C63FF")),
            Spacer(1, 0.3*cm),
        ]

        if not history:
            story.append(Paragraph("No chat history found.", styles["Normal"]))
        else:
            for entry in reversed(history):   # chronological order
                ts  = entry.get("timestamp", "")
                u   = entry.get("user_msg",  "")
                b   = entry.get("bot_reply", "").replace("\n", "<br/>")
                story.append(Paragraph(f"<b>[{ts}]</b>", ts_style))
                story.append(Paragraph(f"You: {u}", user_style))
                story.append(Paragraph(f"Bot: {b}", bot_style))

        doc.build(story)
        return filename

    except ImportError:
        # Write a plain-text fallback
        txt_file = filename.replace(".pdf", ".txt")
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(f"Smart AI Assistant — Chat History\nUser: {username}\n")
            f.write("=" * 60 + "\n")
            for entry in reversed(history):
                f.write(f"[{entry.get('timestamp','')}]\n")
                f.write(f"You: {entry.get('user_msg','')}\n")
                f.write(f"Bot: {entry.get('bot_reply','')}\n\n")
        return txt_file + " (PDF library missing; saved as .txt)"

    except Exception as exc:
        return f"Export failed: {exc}"
