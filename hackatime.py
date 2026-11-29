from pathlib import Path
import configparser
import httpx

config = configparser.ConfigParser()
path = Path.home() / ".wakatime.cfg"
config.read(path)

url = config["settings"]["api_url"] + "/users/current/statusbar/today"
api_key = config["settings"]["api_key"]

def get_today_status(api_key, address):
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        r = httpx.get(address, headers=headers, timeout=10.0)
        r.raise_for_status()
        data = r.json()
        d = {"text": data["data"]["grand_total"]["text"], "total_seconds": data["data"]["grand_total"]["total_seconds"]}
        return d
    except (httpx.RequestError, httpx.HTTPStatusError):
        return None
        
    

if __name__ == "__main__":
    print(get_today_status(api_key, url))
