from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, ProgressBar, Label, Input, DataTable
from textual.containers import Vertical
import db
import timer # type: ignore
import hackatime
from textual.screen import ModalScreen


class NumberInputModal(ModalScreen):
    BINDINGS = [('escape', 'cancel', 'Cancel')]

    CSS = '''
    NumberInputModal {
        align: center middle;
    }

    #dialog {
        width: 40;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }
'''

    def __init__(self, prompt: str, placeholder: str):
        super().__init__()
        self.prompt = prompt
        self.placeholder = placeholder

    def compose(self) -> ComposeResult:
        with Vertical(id = "dialog"):
            yield Label(self.prompt)
            yield Input(placeholder=self.placeholder)

    def _on_input_submitted(self, event: Input.Submitted):
        try: 
            value = float(event.value.strip())
            if value <= 0:
                raise ValueError
            self.dismiss(value)
        except ValueError:
            self.notify("Please enter a valid number greater than 0", severity="error")

    def action_cancel(self):
        self.dismiss(None)
        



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

    DataTable{
        margin: 0 2 1 2;
        height: auto;
    }
    """

    BINDINGS = [("q", "quit", "Quit"),
                ("s", "start_session", "Start new session"),
                ("p", "toggle_pause", "Toggle/Pause"),
                ("g", "set_goal", "Set Goal"),
                ("r", "refresh", "Refresh")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Loading Hackatime...", id="status")
        yield Label("Pomodoro Progress", classes="bar-label")
        yield ProgressBar(id = "pomo-bar", show_eta=False)
        yield Label("Daily Goal Progress", classes="bar-label")
        yield ProgressBar(id = "goal-bar", show_eta=False)
        yield DataTable(id = "history-table")
        yield Footer()

    def action_set_goal(self):
        def handle_goal(hours):
            if hours is None:
                return
            seconds = int(hours*3600)
            db.set_setting("daily_target_goal", str(seconds))
            self.notify(f"Daily goal set to {hours}h")
            self.refresh_stat()

        self.push_screen(
            NumberInputModal("Daily Goal (hours):", "eg. 3 or 2.5"),
            handle_goal,
        )

    def action_start_session(self):
        def handle_start(minutes):
            if minutes is None:
                return
            target_seconds = int(minutes*60)
            data = hackatime.get_today_status(hackatime.api_key, hackatime.url)
            if data is None:
                self.notify("Cannot start session while offline.", severity="warning")
                return
            today_second = data["total_seconds"]
            db.start_session("devdial", target_seconds, int(today_second))
            self.notify(f"Started {minutes}m session")
            self.refresh_stat()

        self.push_screen(
            NumberInputModal("Pomodoro Duration Minutes:", "eg. 25 or 50"),
            handle_start,
        )

    
    def refresh_stat(self):
        data = timer.sync_active_sessions()
        if data.get("offline"):
            self.notify("Offline —– retrying in 30 secs", severity="warning")
            connection = False
            return connection
        else:
            connection = True
        if data.get("just_completed"):
            self.bell()
            self.notify("Pomodoro complete! Time for a break. ", title="Session", timeout=10)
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
        self.refresh_history()
        return connection


    def action_refresh(self):
        if self.refresh_stat():
            self.notify("Synced with hackatime.")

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
        table = self.query_one("#history-table", DataTable)
        table.add_columns("Tag", "Target", "Verified", "Status")
        self.refresh_stat()
        self.set_interval(10, self.refresh_stat)

    def refresh_history(self):
        table = self.query_one("#history-table", DataTable)
        table.clear()
        for row in db.get_recent_session(5):
            _, tag, target_sec, verified_sec, _, status, _ = row
            table.add_row(
                tag,
                timer.format_duration(target_sec),
                timer.format_duration(verified_sec),
                status.upper()
            )

def main():
    DevDialApp().run()

if __name__ == "__main__":
   main()