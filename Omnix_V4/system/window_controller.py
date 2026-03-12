# Omnix V4 module
import pygetwindow as gw
from loguru import logger


class WindowController:

    @staticmethod
    def get_active_window():

        window = gw.getActiveWindow()

        if window:

            return window.title

        return "unknown"

    @staticmethod
    def focus_window(title):

        windows = gw.getWindowsWithTitle(title)

        if windows:

            logger.info(f"Focusing window: {title}")

            windows[0].activate()

    @staticmethod
    def minimize_window():

        window = gw.getActiveWindow()

        if window:

            logger.info("Minimizing window")

            window.minimize()

    @staticmethod
    def maximize_window():

        window = gw.getActiveWindow()

        if window:

            logger.info("Maximizing window")

            window.maximize()
