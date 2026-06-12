import os
from dotenv import load_dotenv
from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Field, SQLModel, Session, create_engine, select, or_

# Cargar variables de entorno desde el archivo .env
load_dotenv()

app = FastAPI(
    title="API Facultad",
    description="Sistema para consultar asignaturas matriculadas agrupadas por alumno."
)

# ==========================================
# 1. CONFIGURACIÓN Y CONEXIÓN A LA BBDD
# ==========================================

db_username = os.getenv('USER_DB')
db_password = os.getenv('PASSWORD_DB')
db_host = os.getenv('HOST_DB')

# Conexión a la base de datos facultad usando PyMySQL
url_connection = f'mysql+pymysql://{db_username}:{db_password}@{db_host}:3306/facultad'
engine = create_engine(url_connection)

def get_session():
    with Session(engine) as session:
        yield session

# Inyección de dependencia para las rutas
session_dep = Annotated[Session, Depends(get_session)]


# ==========================================
# 2. MODELOS ORM (Esquema de Base de Datos)
# ==========================================

class Alumno(SQLModel, table=True):
    __tablename__ = "alumno"
    
    idAlumno: str = Field(primary_key=True)
    NIF: str
    nombre: str
    apellido1: str
    apellido2: str | None = Field(default=None)
    email: str


class Asignatura(SQLModel, table=True):
    __tablename__ = "asignatura"
    
    idAsignatura: str = Field(primary_key=True)
    nombre: str
    curso: int
    creditos: float


class Matricula(SQLModel, table=True):
    __tablename__ = "matricula" 
    
    idAlumno: str = Field(primary_key=True)
    idAsignatura: str = Field(primary_key=True)
    nota: float | None = Field(default=None)


# ==========================================
# 3. MODELOS DE RESPUESTA (DTOs para el JSON)
# ==========================================

class AsignaturaDetalleOut(SQLModel):
    """Formato para las asignaturas dentro de un alumno"""
    id_asignatura: str
    nombre: str
    curso: int
    creditos: float
    nota: float | None = None


class AlumnoConAsignaturasOut(SQLModel):
    """Formato final de salida: Alumno y su lista de asignaturas"""
    id_alumno: str
    nif: str
    nombre_completo: str
    email: str
    asignaturas: list[AsignaturaDetalleOut] = []


# ==========================================
# 4. RUTA / ENDPOINT
# ==========================================

@app.get("/alumnos/asignaturas", response_model=list[AlumnoConAsignaturasOut])
def get_alumno_asignaturas(termino: str, session: session_dep):
    """
    Busca alumnos por NIF, Email o Apellido, agrupando sus asignaturas correspondientes.
    """
    # Consulta uniendo las tres tablas basadas en campos comunes
    statement = (
        select(Alumno, Asignatura, Matricula)
        .join(Matricula, Asignatura.idAsignatura == Matricula.idAsignatura)
        .join(Alumno, Matricula.idAlumno == Alumno.idAlumno)
        .where(
            or_(
                Alumno.NIF == termino,
                Alumno.email == termino,
                Alumno.apellido1.contains(termino)
            )
        )
    )
    
    results = session.exec(statement).all()
    
    # Si la consulta no devuelve ninguna fila, lanzamos un 404
    if not results:
        raise HTTPException(
            status_code=404, 
            detail=f"No se encontró ningún alumno o asignaturas para: '{termino}'"
        )
        
    # Diccionario intermedio para organizar la agrupación en memoria
    alumnos_dict = {}
    
    for alumno, asignatura, matricula in results:
        # Si es la primera vez que procesamos a este alumno, creamos su nodo principal
        if alumno.idAlumno not in alumnos_dict:
            apellido2_str = f" {alumno.apellido2}" if alumno.apellido2 else ""
            
            alumnos_dict[alumno.idAlumno] = AlumnoConAsignaturasOut(
                id_alumno=alumno.idAlumno,
                nif=alumno.NIF,
                nombre_completo=f"{alumno.nombre} {alumno.apellido1}{apellido2_str}",
                email=alumno.email,
                asignaturas=[]
            )
        
        # Estructuramos los datos de la asignatura de la fila actual
        asig_out = AsignaturaDetalleOut(
            id_asignatura=asignatura.idAsignatura,
            nombre=asignatura.nombre,
            curso=asignatura.curso,
            creditos=asignatura.creditos,
            nota=matricula.nota
        )
        
        # Añadimos la asignatura directamente a la lista de ese alumno específico
        alumnos_dict[alumno.idAlumno].asignaturas.append(asig_out)
    
    # Retornamos los valores organizados del diccionario como una lista limpia
    return list(alumnos_dict.values())