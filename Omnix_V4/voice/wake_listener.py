import speech_recognition as sr
import time
import threading


class WakeListener:

    def __init__(self, activation_callback):

        self.activation_callback = activation_callback

        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        self.stop_listening = None

        self.cooldown = 2
        self.last_trigger = 0

        self.wake_words = ["omnix", "hey omnix"]
        self.exit_words = ["exit omnix", "shutdown omnix"]

        self._lock = threading.Lock()

    def start(self):

        if self.stop_listening:
            return

        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

        print("Wake listener started...")

        self.stop_listening = self.recognizer.listen_in_background(
            self.microphone,
            self._callback,
            phrase_time_limit=3
        )

    def stop(self):

        if self.stop_listening:
            try:
                self.stop_listening(wait_for_stop=True)
            except Exception:
                pass

            self.stop_listening = None

    def _activate(self, exit_requested=False):

        threading.Thread(
            target=self.activation_callback,
            kwargs={"exit_requested": exit_requested},
            daemon=True
        ).start()

    def _callback(self, recognizer, audio):

        try:

            if time.time() - self.last_trigger < self.cooldown:
                return

            with self._lock:
                text = recognizer.recognize_google(audio).lower()

            if any(word in text for word in self.exit_words):

                print("Exit command detected")
                self._activate(exit_requested=True)

                self.last_trigger = time.time()
                return

            if any(word in text for word in self.wake_words):

                print("Omnix wake word detected")

                self._activate()

                self.last_trigger = time.time()

        except sr.UnknownValueError:
            pass
        except Exception:
            pass