import os

from dotenv import load_dotenv

from fastapi import FastAPI, Depends, Query, HTTPException
from typing import Annotated
from sqlmodel import Field, Session, create_engine, select, SQLModel

load_dotenv()

# Define the SQLModel and connection
db_username = os.getenv('USER_DB')
db_password = os.getenv('PASSWORD_DB')
db_host = os.getenv('HOST_DB')
db_name = os.getenv('NAME_DB')

url_connection = f'mysql+pymysql://{db_username}:{db_password}@{db_host}:3306/{db_name}'
engine = create_engine(url_connection)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

session_dep = Annotated[Session, Depends(get_session)]

# Define models
class HeroBase(SQLModel):
    name: str = Field(index=True)
    age: int | None = Field(default=None, index=True)


class Hero(HeroBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    secret_name: str


class HeroPublic(HeroBase):
    id: int


class HeroCreate(HeroBase):
    secret_name: str


class HeroUpdate(HeroBase):
    name: str | None = None
    age: int | None = None
    secret_name: str | None = None

# API - PATHS
app = FastAPI()


@app.get('/')
def root():
    return {'message': 'Hello World'}

@app.on_event('startup')
def on_startup():
    create_db_and_tables()


@app.post("/heroes/", response_model=HeroPublic)
def create_hero(hero: HeroCreate, session: session_dep):
    db_hero = Hero.model_validate(hero)
    session.add(db_hero)
    session.commit()
    session.refresh(db_hero)
    return db_hero


@app.get("/heroes/", response_model=list[HeroPublic])
def read_heroes(
    session: session_dep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
):
    heroes = session.exec(select(Hero).offset(offset).limit(limit)).all()
    return heroes


@app.get("/heroes/{hero_id}", response_model=HeroPublic)
def read_hero(hero_id: int, session: session_dep):
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    return hero

@app.get("/heroes/buscar/", response_model=list[HeroPublic])
def search_heroes(
    session: session_dep,
    hero_name: str | None = None,
    age_min: int | None = None,
    age_max: int | None = None,
):
    # 1. Consulta base
    statement = select(Hero)
    hero_name: str | None = None
    # 2. FILTRO DE TEXTO PARCIAL (No importa mayúsculas/minúsculas ni el orden)
    if hero_name:
        # Buscamos si el texto introducido está "dentro" del campo name
        # .contains() genera automáticamente un WHERE name LIKE '%texto%' en SQL
        statement = statement.where(Hero.name.contains(hero_name))

    # 3. FILTROS DE EDAD (Solo se activan si el usuario escribe un número)
    if age_min is not None:
        statement = statement.where(Hero.age >= age_min)
        
    if age_max is not None:
        statement = statement.where(Hero.age <= age_max)

    # 4. Ejecutamos la consulta final
    results = session.exec(statement).all()
    return results




@app.patch("/heroes/{hero_id}", response_model=HeroPublic)
def update_hero(hero_id: int, hero: HeroUpdate, session: session_dep):
    hero_db = session.get(Hero, hero_id)
    if not hero_db:
        raise HTTPException(status_code=404, detail="Hero not found")
    hero_data = hero.model_dump(exclude_unset=True)
    hero_db.sqlmodel_update(hero_data)
    session.add(hero_db)
    session.commit()
    session.refresh(hero_db)
    return hero_db


@app.delete("/heroes/{hero_id}")
def delete_hero(hero_id: int, session: session_dep):
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    session.delete(hero)
    session.commit()
    return {"ok": True}

@app.post("/heroes/masivo/", response_model=list[HeroPublic])
def create_heroes_bulk(heroes: list[HeroCreate], session: session_dep):
    db_heroes = []
    for hero in heroes:
        db_hero = Hero.model_validate(hero)
        session.add(db_hero)
        db_heroes.append(db_hero)
    
    session.commit()
    
    # Refrescamos todos los héroes para capturar sus nuevos IDs
    for db_hero in db_heroes:
        session.refresh(db_hero)
        
    return db_heroes

@app.delete("/heroes/vaciar-todo/")
def delete_all_heroes(session: session_dep):
    # Seleccionamos todos los registros de la tabla
    statement = select(Hero)
    heroes = session.exec(statement).all()
    
    # Los borramos uno a uno en la sesión
    for hero in heroes:
        session.delete(hero)
        
    session.commit()
    return {"message": f"Se han eliminado {len(heroes)} héroes. ¡Tabla limpia!"}

