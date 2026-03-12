import threading

from voice.tts_engine import OfflineTTS
from voice.speech_recognizer import SpeechRecognizer


class VoiceManager:

    def __init__(self, agent_controller):

        self.agent = agent_controller

        self.tts = OfflineTTS()
        self.recognizer = SpeechRecognizer()

        self.running = True

    def start(self):

        thread = threading.Thread(target=self._voice_loop, daemon=True)
        thread.start()

    def _voice_loop(self):

        print("Voice system ready...")

        while self.running:

            text = self.recognizer.listen_command()

            if not text:
                continue

            print("User:", text)

            try:

                response = self.agent.process_command(text)

                print("Agent response:", response)

                if response:
                    self.tts.speak(response)

            except Exception as e:
                print("Voice command error:", e)

    def speak(self, text):
        self.tts.speak(text)

    def shutdown(self):
        self.running = False
        self.tts.shutdown()
