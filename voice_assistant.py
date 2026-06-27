"""
voice_assistant.py
===================
Provides speech-to-text (STT) and text-to-speech (TTS) capabilities.
Degrades gracefully when audio libraries are unavailable.

Author : Smart AI Assistant Project
"""

import threading


class VoiceAssistant:
    """
    Wraps SpeechRecognition (STT) and pyttsx3 (TTS).
    Voice mode can be toggled at runtime.
    """

    def __init__(self):
        self.voice_mode = False          # voice ON/OFF toggle
        self._tts_engine = None
        self._recognizer  = None
        self._microphone  = None
        self._available   = False        # True only when both libs loaded OK

        self._load_engines()

    # ── Initialisation ────────────────────────

    def _load_engines(self):
        """Try to import audio libraries; set _available flag accordingly."""
        try:
            import pyttsx3
            import speech_recognition as sr

            self._tts_engine = pyttsx3.init()
            self._tts_engine.setProperty("rate",   160)   # words per minute
            self._tts_engine.setProperty("volume", 0.9)

            self._recognizer = sr.Recognizer()
            self._microphone = sr.Microphone()
            self._available  = True

        except ImportError:
            # Libraries not installed — silently disable voice features
            self._available = False
        except Exception:
            # Hardware not available (no mic / no audio device)
            self._available = False

    # ── Public API ────────────────────────────

    @property
    def is_available(self) -> bool:
        """True when audio hardware + libraries are ready."""
        return self._available

    def toggle_voice_mode(self) -> bool:
        """
        Toggle voice mode ON/OFF.

        Returns:
            New state of voice_mode.
        """
        if not self._available:
            return False
        self.voice_mode = not self.voice_mode
        return self.voice_mode

    def speak(self, text: str):
        """
        Convert text to speech in a background thread.
        No-op when voice mode is off or libraries are unavailable.
        """
        if not (self.voice_mode and self._available):
            return

        # Strip markdown bold markers before speaking
        clean = text.replace("**", "").replace("*", "")

        def _speak():
            try:
                self._tts_engine.say(clean)
                self._tts_engine.runAndWait()
            except Exception:
                pass   # fail silently — GUI is the primary interface

        threading.Thread(target=_speak, daemon=True).start()

    def listen(self) -> str:
        """
        Capture a spoken phrase from the microphone and return the text.

        Returns:
            Recognised text string, or empty string on failure.
        """
        if not (self.voice_mode and self._available):
            return ""

        try:
            import speech_recognition as sr
            with self._microphone as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self._recognizer.listen(source, timeout=5)
            return self._recognizer.recognize_google(audio)
        except Exception:
            return ""

    def get_status_label(self) -> str:
        """Return a short status string for the GUI status bar."""
        if not self._available:
            return "🔇 Voice: unavailable (install SpeechRecognition + pyttsx3)"
        return "🎙️ Voice: ON" if self.voice_mode else "🔇 Voice: OFF"
