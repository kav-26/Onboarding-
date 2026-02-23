import json
import os

def load_tasks(file):
    if not os.path.exists(file):
        return {}
    return json.load(open(file))


def save_tasks(file, data):
    json.dump(data, open(file, "w"), indent=2)


def init_tasks_for_user(user_id, role):
    base_tasks = {
        "foundations": ["Read company policies", "Setup account"],
        "role_specific": ["Complete role SOP", "Finish onboarding quiz"]
    }
    return base_tasks
