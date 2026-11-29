import db
import hackatime

def format_duration(seconds):
    seconds = max(0, int(seconds))
    hour, remainder = divmod(seconds, 3600)
    minute, second = divmod(remainder, 60)
    if hour == 0:
        return f"{minute:02d}m {second:02d}s"
    else:
        return f"{hour}h {minute:02d}m {second:02d}s"

def calculate_progress(today_seconds, start_hackatime_seconds, target_seconds, daily_goal_seconds):
    today_seconds = max(0, int(today_seconds))
    verified_seconds = max(0, today_seconds - start_hackatime_seconds)
    remaining_seconds = max(0, target_seconds - verified_seconds)
    remaining_goal = max(0, daily_goal_seconds - today_seconds)
    is_completed = True if verified_seconds >=target_seconds else False
    result = {"verified_seconds": verified_seconds, "remaining_session": remaining_seconds, 
         "remaining_goal": remaining_goal, "is_completed": is_completed}
    return result

def sync_active_sessions():
    status = hackatime.get_today_status(hackatime.api_key, hackatime.url)
    if status is None:
        return {"offline": True}
    today_seconds = status["total_seconds"]
    goal_str = db.get_setting("daily_target_goal")
    if goal_str:
        daily_goal = int(goal_str)
    else:
        daily_goal = 36000
    session = db.get_active_session()
    if session == None:
        return {
                    "daily_goal": daily_goal,
                    "today_seconds": today_seconds, 
                    "remaining_goal": max(0, daily_goal - int(today_seconds)),
                    "active_session": None
                }
    else:
        session_id, _, target_seconds, _, start_hackatime_seconds, session_status, _ = session

    progress = calculate_progress(today_seconds, start_hackatime_seconds, target_seconds, daily_goal)
    just_completed=False
    if session_status == "running":
        if progress["is_completed"]:
            new_status = "completed"
            just_completed = True

        else:
            new_status = "running"
        db.update_session(session_id, progress["verified_seconds"], new_status)

    progress.update({
        "today_seconds": int(today_seconds),
        "target_seconds": target_seconds,
        "daily_goal": daily_goal,
        "status": new_status if session_status == "running" else session_status,
        "just_completed": just_completed
    })

    return progress



    

if __name__ == "__main__":
    db.init_db()
    print(sync_active_sessions())

