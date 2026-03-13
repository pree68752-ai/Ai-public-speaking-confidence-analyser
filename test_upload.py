import requests
import os

session = requests.Session()
# Register and Login
try:
    session.post('http://localhost:8000/api/auth/register/', data={'username': 'testuser', 'password': 'testpassword', 'email': 'test@example.com'})
except Exception:
    pass

login_res = session.post('http://localhost:8000/api/auth/login/', data={'username': 'testuser', 'password': 'testpassword'})
print("Login status:", login_res.status_code)

# Get CSRF token
session.get('http://localhost:8000/api/auth/profile/')
csrf_token = session.cookies.get('csrftoken')
print("CSRF Token:", csrf_token)

# Upload a file
tests_dir = os.path.join('media', 'uploads')
files = os.listdir(tests_dir)
webm_files = [f for f in files if f.endswith('.webm')]
if not webm_files:
    print("No webm files found")
    exit(1)

file_to_upload = os.path.join(tests_dir, webm_files[0])
print(f"Uploading {file_to_upload}...")

with open(file_to_upload, 'rb') as f:
    files = {'media': ('session.webm', f, 'video/webm')}
    data = {'input_type': 'live_video'}
    headers = {'X-CSRFToken': csrf_token} if csrf_token else {}
    response = session.post('http://localhost:8000/api/analyze/', files=files, data=data, headers=headers)

print("Analyze status:", response.status_code)
print(response.json())
