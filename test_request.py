import requests
r = requests.post("http://127.0.0.1:5000/analyze", timeout=120, json={
    "source": "test", "name": "Riya", "email": "riya@example.com", "subject": "Support: login broken",
    "message": "I can't log in since morning and I have a demo in 1 hour. Please help!"})
print(r.status_code, r.json())
