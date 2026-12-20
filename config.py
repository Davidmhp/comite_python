import os
import re
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "comite_final_db")
DB_SCHEMA = os.getenv("DB_SCHEMA", "comite")
SOCIO_DB_USER = os.getenv("SOCIO_DB_USER", "socio_basico")
SOCIO_DB_PASSWORD = os.getenv("SOCIO_DB_PASSWORD")

if not SOCIO_DB_PASSWORD:
    raise RuntimeError("Falta SOCIO_DB_PASSWORD en el archivo .env")

if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", DB_SCHEMA):
    raise RuntimeError("DB_SCHEMA inválido")