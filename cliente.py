# client.py
import sys
import getpass
import requests
from requests.auth import HTTPBasicAuth

BASE = "http://127.0.0.1:5000"

class Client:
    def __init__(self):
        self.sess = requests.Session() # Para recordar los headers (el usuario y la contraseña)
        self.username = None
        self.password = None

    @property
    def is_logged_in(self):
        return self.username is not None and self.password is not None

    def login(self):
        print("\n== Login ==")
        u = input("Nombre: ").strip()

        p = getpass.getpass("Contraseña: ").strip()

        r = self.sess.post(f"{BASE}/login", json={"usuario": u, "contraseña": p})
        print(r.status_code, r.json())

        if r.status_code == 200:
            self.username, self.password = u, p
        else:
            print("Error en login.")

    def logout(self):
        self.username = None
        self.password = None
        print("Log out.") # el cliente olvida las credenciales

    def register(self):
        print("\n== Registro ==")
        u = input("Nombre: ").strip()
        p = getpass.getpass("Contraseña: ").strip()
        r = self.sess.post(f"{BASE}/registro", json={"usuario": u, "contraseña": p})
        print(r.status_code, r.json())

    def tareas(self):
        print("\n== /tareas (GET, Basic Auth, HTML) ==")
        if not self.is_logged_in:
            print("Debe estar logueado para acceder.")
            return
        r = self.sess.get(f"{BASE}/tareas", auth=HTTPBasicAuth(self.username, self.password))
        print("Status:", r.status_code)
        print("Content-Type:", r.headers.get("Content-Type", ""))
        print((r.text[:500] + ("..." if len(r.text) > 500 else "")))

def main():
    c = Client()
    actions = {
        "1": ("Registro (POST /registro)", c.register),
        "2": ("Login (POST /login)", c.login),
        "3": ("tareas (guardar usuario y contraseña)", c.tareas),
        "4": ("Logout (olvidar el usuario y contraseña)", c.logout),
        "q": ("Salir", None),
    }
    while True:
        print("\n=== Opciones ===", f"[Usuario: {c.username}]" if c.is_logged_in else "[Usuario no logeado]")
        for k, (label, _) in actions.items():
            print(f" {k}) {label}")
        choice = input("> ").strip().lower()
        if choice == "q":
            print("Salir")
            sys.exit(0)
        action = actions.get(choice)
        if not action:
            print("Opcion no valida.")
            continue
        _, fn = action
        fn()

if __name__ == "__main__":
    main()
