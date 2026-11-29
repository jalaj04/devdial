from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, ProgressBar, Label
import db
import timer
import hackatime

class DevDialApp(App):

    CSS = """
    #status{
        border: round green;
        padding: 1 2;
        margin: 1 2;
    }
    .bar-label {
        margin: 1 2 0 2;
        color: $text-muted;
    }
    ProgressBar{
        margin: 0 2 1 2;
    }
    """

    BINDINGS = [("q", "quit", "Quit"),
                ("s", "start_session", "Start 50m"),
                ("p", "toggle_pause", "Toggle/Pause"),
                ("r", "refresh", "Refresh")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Loading Hackatime...", id="status")
        yield Label("Pomodoro Progress", classes="bar-label")
        yield ProgressBar(id = "pomo-bar", show_eta=False)
        yield Label("Daily Goal Progress", classes="bar-label")
        yield ProgressBar(id = "goal-bar", show_eta=False)
        yield Footer()


    def refresh_stat(self):
        data = timer.sync_active_sessions()
        pomo_bar = self.query_one("#pomo-bar", ProgressBar)
        goal_bar = self.query_one("#goal-bar", ProgressBar)
        if "active_session" in data:
            today = timer.format_duration(data["today_seconds"])
            goal = timer.format_duration(data["remaining_goal"])
            text = f"No active session\n Today: {today} \n Goal:{goal}"

            pomo_bar.update(total=1, progress=0)
            goal_bar.update(total=data["daily_goal"], progress=int(data["today_seconds"]))
        else:
            verified = timer.format_duration(data["verified_seconds"])
            remaining = timer.format_duration(data["remaining_session"])
            goal = timer.format_duration(data["remaining_goal"])
            text = f"""Session Active \n Verified seconds = {verified} \n Remaining seconds = {remaining} \n Goal: {goal}"""

            pomo_bar.update(total=data["target_seconds"], progress=data["verified_seconds"])
            goal_bar.update(total=data["daily_goal"], progress=int(data["today_seconds"]))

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