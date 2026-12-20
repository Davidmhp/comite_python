# Sistema Comité de Vivienda (Python POO + PostgreSQL + Yad)

## Requisitos
- Ubuntu/Linux con PostgreSQL
- Python 3.10+
- Yad (`sudo apt install yad`)

## Instalación

1. Dependencias del sistema:
   sudo apt update
   sudo apt install postgresql python3-venv yad -y

2. Crear la base de datos:
   sudo -u postgres createdb comite_final_db

3. Cargar esquema, roles, datos y permisos:
   cat schema.sql | sudo -u postgres psql -d comite_final_db
   cat roles.sql | sudo -u postgres psql -d comite_final_db
   cat seed.sql | sudo -u postgres psql -d comite_final_db
   cat permisos.sql | sudo -u postgres psql -d comite_final_db

4. Configurar entorno:
   cp .env.example .env
   # editar .env con la contraseña real de socio_basico

5. Instalar dependencias Python:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

6. Ejecutar:
   python3 main.py

## Credenciales de prueba
- Presidente: presi123
- Tesorero:   teso123
- Secretario: secre123
- Socio:      RUT 11111111-1, contraseña 111111

## Nota
Si `psql -f` da "Permiso denegado" por estar el archivo en /home, usar:
cat archivo.sql | sudo -u postgres psql -d comite_final_db

