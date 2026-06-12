from datetime import date
import re
from sqlmodel import SQLModel, Field
from pydantic import field_validator

# 1. LA BASE: Contiene todos los campos comunes que comparten la API y la Base de Datos
class AlumnoBase(SQLModel):
    nombre: str = Field(max_length=255)
    fechaNacimiento: date = Field(nullable=False, index=True)
    NIF: str = Field(max_length=9, unique=True, nullable=False)
    apellido1: str = Field(max_length=255, nullable=False)
    apellido2: str | None = Field(default=None, max_length=255, nullable=True) 
    email: str = Field(max_length=255, nullable=False, unique=True)
    direccion: str = Field(max_length=255)
    codigoPostal: str = Field(max_length=10)
    municipio: str = Field(max_length=255)
    provincia: str = Field(max_length=255)
    beca: bool = Field(default=False)

# 2. PARA VALIDAR ENTRADAS: Hereda los campos de la base y obliga a ejecutar el validador del NIF
class AlumnoCreate(AlumnoBase):
    @field_validator("NIF")
    @classmethod
    def validar_NIF(clase, valor: str) -> str:
        # Limpieza inicial
        valor = valor.strip().upper()
        
        # Validar formato visual (8 números y 1 letra) antes de hacer matemáticas
        if not re.match(r"^\d{8}[A-Z]$", valor):
            raise ValueError("El NIF debe constar de 8 números seguidos de una letra (Ej: 12345678A).")
            
        # Validación matemática de la letra
        letras = "TRWAGMYFPDXBNJZSQVHLCKE"
        resto = int(valor[:-1]) % 23
        
        if letras[resto] != valor[-1]:
            raise ValueError(f"NIF inválido. La letra matemática esperada para esos números era '{letras[resto]}'.")
        
        return valor
    
    @field_validator("email")
    @classmethod
    def validar_email(clase, valor: str) -> str:
        # 1. Limpieza: quitamos espacios invisibles y lo pasamos a minúsculas
        # Así evitamos que guarden "Correo@Email.com" y "correo@email.com" como distintos
        valor = valor.strip().lower()
        
        # 2. Expresión regular estándar para validar la estructura de un email
        # Comprueba que tenga: texto + @ + texto + . + texto (de 2 a 4 letras para el dominio)
        patron_email = r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,4}$"
        
        if not re.match(patron_email, valor):
            raise ValueError("El formato del correo electrónico no es válido (Ej: usuario@dominio.com).")
            
        # 3. Siempre devolvemos el valor limpio
        return valor

# 3. PARA LA BASE DE DATOS: Hereda los campos y le añade el ID autoincremental de MariaDB
class Alumno(AlumnoBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    
    def __str__(self):
        return f"Alumno(id={self.id}, nombre='{self.nombre}', NIF='{self.NIF}', email='{self.email}')"
        
    def __repr__(self):
        return self.__str__()