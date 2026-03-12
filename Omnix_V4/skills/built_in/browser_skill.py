import webbrowser
from system.app_controller import AppController


class BrowserSkill:

    name = "browser_action"

    def run(self, params):

        action = params.get("action")

        if action == "open_browser":
            return AppController.open_app("chrome")

        elif action == "open_url":
            url = params.get("url")
            webbrowser.open(url)
            return "success"

        return "error"