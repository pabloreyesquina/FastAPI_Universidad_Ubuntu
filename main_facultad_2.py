from contextlib import asynccontextmanager
from typing import List
from fastapi import FastAPI, HTTPException, status, Request
from fastapi.staticfiles import StaticFiles 
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlmodel import select 
from datetime import date

# Importamos la inicialización y tu dependencia empaquetada 'session_dep'
from BBDD.Conexion.database_facultad2 import inicializar_base_de_datos, session_dep

# Importamos los modelos
from BBDD.Modelo.alumno import Alumno, AlumnoCreate

# Configuración de las plantillas de Jinja2
templates = Jinja2Templates(directory="templates")

# =====================================================================
# CONFIGURACIÓN DE FASTAPI 
# =====================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    inicializar_base_de_datos()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")

# =====================================================================
# ENDPOINTS / RUTAS DE LA API
# =====================================================================

@app.get("/")
async def bienvenida(request: Request, session: session_dep):
    statement = select(Alumno)
    alumnos_reales = session.exec(statement).all()
    
    return templates.TemplateResponse(
        request, 
        "home.html", 
        context={
            "name": "Facultad 2",
            "lista_alumnos": alumnos_reales  
        }
    )

@app.get("/alumnos/{alumno_id}") 
async def read_alumno(alumno_id: int, request: Request, session: session_dep): 
    alumno = session.get(Alumno, alumno_id)
    if not alumno:
        raise HTTPException(status_code=404, detail="Alumno no encontrado")
    
    return templates.TemplateResponse(
        request, 
        "ficha_alumno.html", 
        context={"alumno": alumno}
    )

@app.get("/alumnos/", response_model=List[Alumno])
async def read_alumnos(session: session_dep):
    statement = select(Alumno)
    alumnos = session.exec(statement).all()
    return alumnos

@app.post("/alumnos/", response_model=Alumno, status_code=status.HTTP_201_CREATED)
async def create_alumno(alumno_in: AlumnoCreate, session: session_dep):
    try:
        alumno_db = Alumno.model_validate(alumno_in)
        session.add(alumno_db)
        session.commit()
        session.refresh(alumno_db)
        return alumno_db
        
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error de integridad al registrar el alumno."
        )

@app.get("/buscar_alumnos")
async def pagina_busqueda_alumnos(
    request: Request,
    session: session_dep,
    becado: int = None,          
    letra: str = None,           
    edad_criterio: str = None    
):
    lista_alumnos = None
    criterio_texto = ""

    if becado is not None:
        tiene_beca = True if becado == 1 else False
        criterio_texto = "Alumnos con Beca" if tiene_beca else "Alumnos sin Beca"
        statement = select(Alumno).where(Alumno.beca == tiene_beca)
        lista_alumnos = session.exec(statement).all()

    elif letra:
        criterio_texto = f"Primer apellido que empieza por '{letra.upper()}'"
        statement = select(Alumno).where(Alumno.apellido1.startswith(letra))
        lista_alumnos = session.exec(statement).all()

    elif edad_criterio == "mayores_25":
        criterio_texto = "Alumnos mayores de 25 años"
        hoy = date.today()
        fecha_corte = hoy.replace(year=hoy.year - 25)
        statement = select(Alumno).where(Alumno.fechaNacimiento <= fecha_corte)
        lista_alumnos = session.exec(statement).all()

    # Mantiene tu archivo físico intacto como pediste
    return templates.TemplateResponse(
        request,
        "formulario_alumno.html",
        context={
            "lista_alumnos": lista_alumnos,
            "criterio": criterio_texto
        }
    )
