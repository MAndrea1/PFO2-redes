import requests
from requests.auth import HTTPBasicAuth

BASE = "http://127.0.0.1:5000"

# register
# payload = {"usuario": "maria", "contraseña": "1234"}
# r = requests.post(f"{BASE}/registro", json=payload)
# print(r.status_code, r.json())

# login
# payload = {"usuario": "maria", "contraseña": "1234"}
# r = requests.post(f"{BASE}/login", json=payload)
# print(r.status_code, r.json())

# HTML
# a) Sin auth
# r = requests.get(f"{BASE}/tareas")
# print("No auth:", r.status_code, r.headers.get("WWW-Authenticate"), r.text[:80], "...")

# b) Con auth
# r = requests.get(f"{BASE}/tareas", auth=HTTPBasicAuth("maria", "1234"))
# print("Con auth:", r.status_code, r.headers.get("Content-Type"))
# print(r.text[:200], "...")  

# c) Con auth incorrecto
r = requests.get(f"{BASE}/tareas", auth=HTTPBasicAuth("maria", "1111"))
print("Auth incorrecto:", r.status_code, r.text)