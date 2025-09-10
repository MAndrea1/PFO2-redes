## Crear y activar un entorno virtual (Windows/PowerShell)

    py -3.12 -m venv .venv
    . .\.venv\Scripts\Activate.ps1


## Instalar dependencias

    pip install -r requirements.txt


## Seleccionar python interpreter en vsc

Ctrl+Shift+P → “Python: Select Interpreter”.
Elegir el que contenga : ".venv\Scripts\python.exe"


## Correr el programa

    python servidor.py


## Correr el cliente
    python cliente.py


## Chequear la base de datos:

Abrir el SQLite shell:

    python -m sqlite3 app.db

En el shell, correr:

    SELECT id, usuario, password_hash, created_at FROM usuarios;




