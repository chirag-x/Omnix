import asyncio
import edge_tts
import threading
import queue
import os
import uuid
import pygame
import re


class OfflineTTS:

    def __init__(self):

        self.queue = queue.Queue()
        self.running = True
        self.speaking = False

        pygame.mixer.init()

        self.voice = "en-US-AriaNeural"

        self.loop = asyncio.new_event_loop()

        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def speak(self, text):

        cleaned = re.sub(r"\*.*?\*", "", text)
        cleaned = re.sub(r"^omnix\s*:\s*", "", cleaned, flags=re.IGNORECASE)

        self.queue.put(cleaned)

    def stop_current(self):
        pygame.mixer.music.stop()

    def flush(self):

        while not self.queue.empty():
            try:
                self.queue.get_nowait()
                self.queue.task_done()
            except:
                break

    def _worker(self):

        asyncio.set_event_loop(self.loop)

        while self.running:

            try:
                text = self.queue.get(timeout=1)
            except queue.Empty:
                continue

            if text is None:
                break

            try:

                self.speaking = True

                print("EDGE TTS SPEAKING:", text)

                filename = f"temp_{uuid.uuid4().hex}.mp3"

                self.loop.run_until_complete(
                    self._generate_audio(text, filename)
                )

                pygame.mixer.music.load(filename)
                pygame.mixer.music.play()

                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)

                pygame.mixer.music.unload()
                os.remove(filename)

            except Exception as e:
                print("TTS ERROR:", e)

            finally:

                self.speaking = False
                self.queue.task_done()

    async def _generate_audio(self, text, filename):

        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(filename)

    def shutdown(self):

        self.running = False
        self.queue.put(None)

        pygame.mixer.quit()