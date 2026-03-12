import speech_recognition as sr
import threading


class SpeechRecognizer:

    def __init__(self, calibrate=True):

        self.recognizer = sr.Recognizer()

        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 300
        self.recognizer.pause_threshold = 0.8
        self.recognizer.phrase_threshold = 0.3

        if not hasattr(SpeechRecognizer, "_shared_mic"):
            SpeechRecognizer._shared_mic = sr.Microphone()

        self.microphone = SpeechRecognizer._shared_mic
        self._lock = threading.Lock()

        if calibrate:
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(
                        source, duration=1)
            except Exception:
                pass

    def listen_command(self):

        try:

            with self._lock:
                with self.microphone as source:

                    print("Listening...")

                    audio = self.recognizer.listen(
                        source,
                        timeout=5,
                        phrase_time_limit=7
                    )

            text = self.recognizer.recognize_google(audio)

            if text:
                return text.lower().strip()

        except Exception:
            return None
