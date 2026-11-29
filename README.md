# devdial

## Description
Devdial is a terminal HUD which works locally, syncing with hackatime and has a pomodoro feature. Using devdial, you can set custom pomodoro timers and daily goals. There is a table that provides information about your last 5 pomodoros. 


![image](goimages/demo.png)

## Features
- Live Hackatime Sync
- Pomodoro and Daily Goal Tracking
- Session History
- Alert messages for Pomodoros

## Tech stack
- Python 3.11+
- TUI Framework: Textual
- Database: SQLite3
- HTTP client: httpx
- Packaging: pyproject.toml
- Alerts: Textual terminal bells


## Installation

**Prerequisites:** Python 3.11+ and Hackatime connected to your code editor.


### Option 1: Quick Install (Recommended):
1. Download `.whl` file from the [latest release](https://www.github.com/jalaj04/devdial/releases/latest)
2. Install and run:
```bash
pip install devdial-0.1.0-py3-none-any.whl
devdial
```

### Option 2: Install from Source
1. Clone the repository and open the directory in terminal
2. Create a virtual environment and activate it
```bash
python -m venv venv
source venv/bin/activate
```
3. Install CLI
```bash
pip install .
```
4. Open the app
```bash
devdial
```
5. Track your daily goals and pomodoros directly from your terminal

## Usage
- `s` - start pomodoro session
- `p` - pause/resume timer
- `g` - update your daily goal
- `r` - force a manual sync with hackatime
- `q` - quit devdial

## AI declaration
I used AI to guide me through some parts of the code and it helped me fix many bugs like using the wrong variables and also guided me in getting help with textual widgets and creating classes.

## Contribution
As always, you can fork this repository and change it as you like.