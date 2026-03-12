# Omnix V4 module
import subprocess
from loguru import logger


class AppController:

    ALLOWED_APPS = {
        "chrome": "start chrome",
        "vscode": "code",
        "notepad": "notepad"
    }

    @staticmethod
    def open_app(app):

        logger.info(f"Opening app: {app}")

        command = AppController.ALLOWED_APPS.get(app.lower())

        if not command:
            logger.warning(f"App not allowed: {app}")
            return "error"

        subprocess.Popen(command, shell=True)

        return "success"

    @staticmethod
    def close_app(app):

        logger.info(f"Closing app: {app}")

        subprocess.Popen(f"taskkill /IM {app}.exe /F", shell=True)

        return "success"