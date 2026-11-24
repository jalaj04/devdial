from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
import db
import timer
import hackatime

class DevDialApp(App):
    BINDINGS = [("q", "quit", "Quit"),
                ("s", "start_session", "Start 50m"),
                ("p", "toggle_pause", "Toggle/Pause"),
                ("r", "refresh", "Refresh")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Loading Hackatime...", id="status")
        yield Footer()

    def refresh_stat(self):
        data = timer.sync_active_sessions()
        if "active_session" in data:
            today = timer.format_duration(data["today_seconds"])
            goal = timer.format_duration(data["remaining_goal"])
            text = f"No active session\n Today: {today} \n Goal:{goal}"
        else:
            verified = timer.format_duration(data["verified_seconds"])
            remaining = timer.format_duration(data["remaining_session"])
            goal = timer.format_duration(data["remaining_goal"])
            text = f"""Session Active \n Verified seconds = {verified} \n Remaining seconds = {remaining} \n Goal: {goal}"""

        self.query_one("#status", Static).update(text)

    def action_refresh(self):
        self.refresh_stat()
        self.notify("Synced with hackatime.")

    def action_start_session(self):
        data = hackatime.get_today_status(hackatime.api_key, hackatime.url)
        today_seconds = data["total_seconds"]
        db.start_session("devdial", 3000, int(today_seconds))
        self.refresh_stat()
        self.notify("Started new 50 min session.")

    def action_toggle_pause(self):
        session = db.get_active_session()
        if not session:
            return
        
        if session:
            session_id,_,_, verified_seconds,_, session_status,_ = session
        if session_status == "running":
            new_status = "paused"
        elif session_status == "paused":
            new_status = "running"

        db.update_session(session_id, verified_seconds, new_status)
        self.notify(f"Session: {new_status}")
        self.refresh_stat()


    def on_mount(self):
        db.init_db()
        self.refresh_stat()
        self.set_interval(30, self.refresh_stat)


if __name__ == "__main__":
    DevDialApp().run()