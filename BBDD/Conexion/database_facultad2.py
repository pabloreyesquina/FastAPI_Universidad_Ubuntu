import os
from typing import Annotated
from dotenv import load_dotenv
from fastapi import Depends  # <- Corrección: Faltaba importar Depends de fastapi
import pymysql
from sqlmodel import Session, SQLModel, create_engine

# Cargar variables de entorno
load_dotenv()

# 3. Recogemos tus variables personalizadas del .env
db_username = os.getenv('USER_DB')
db_password = os.getenv('PASSWORD_DB')
db_host = os.getenv('HOST_DB')
db_port = os.getenv('PORT_DB', '3306')  # Añadimos puerto por defecto por seguridad
db_name = 'facultad2'                   # Centralizamos el nombre de la BD aquí

# Conexión a la base de datos facultad usando PyMySQL
url_connection = f'mysql+pymysql://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}'

# 4. Fusionamos la creación del motor usando tu variable 'url_connection' y activando el echo
engine = create_engine(url_connection, echo=True)

# Esta función obtiene la sesión de la base de datos para usarla en los endpoints de FastAPI
def get_session():
    with Session(engine) as session:
        yield session  # Entrega la sesión al endpoint y la cierra al terminar

# esta variable session_dep "empaqueta" la sesión con los datos de la BD 
session_dep = Annotated[Session, Depends(get_session)]

# Función principal para inicializar todo el sistema de datos
def inicializar_base_de_datos():
    # PASO 1: Conectarse al servidor de MySQL sin especificar base de datos para crearla si no existe
    conexion_servidor = pymysql.connect(
        host=db_host,          # <- Corrección: Usamos las variables que definiste arriba
        user=db_username,      # <- Corrección: Usamos db_username
        password=db_password,  # <- Corrección: Usamos db_password
        port=int(db_port)      # <- Corrección: Aseguramos el entero del puerto
    )
    try:
        with conexion_servidor.cursor() as cursor:
            # Crea la base de datos solo si no existe en el servidor
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4;")
            print(f"-> [SERVER] Comprobación completada: Base de datos '{db_name}' lista.")
    finally:
        conexion_servidor.close()

    # PASO 2: Ahora que la base de datos existe, SQLModel crea todas las tablas 
    # basándose en los modelos que hayas importado en tu archivo main.
    SQLModel.metadata.create_all(engine)
    print("-> [SQLMODEL] Tablas sincronizadas y creadas con éxito.")




