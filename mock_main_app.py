import json

def get_data():
    with open('mock_data.json', 'r') as f:
        return json.load(f)

def get_user_by_github_username(username):
    data = get_data()
    for user in data['users']:
        if user['github_username'] == username:
            return user
    return None

def get_tasks_for_user(internal_id):
    data = get_data()
    user_tasks = [task for task in data['tasks'] if task['assigned_to'] == internal_id and task['status'] != 'Done']
    return user_tasks

def update_task_status(task_id, new_status):
    # Bu fonksiyon normalde veritabanını günceller. Biz sadece print ile simüle ediyoruz.
    print(f"--- MOCK APP: Görev {task_id} durumu '{new_status}' olarak güncellendi. ---")
    return {"success": True, "task_id": task_id, "new_status": new_status}