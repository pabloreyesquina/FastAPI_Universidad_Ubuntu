# 1. Usamos una imagen oficial de Python ligera como base
FROM python:3.11-slim

# 2. Establecemos el directorio de trabajo dentro del contenedor
WORKDIR /app

# 3. Copiamos los archivos de requerimientos para instalar las dependencias
COPY requirements.txt .

# 4. Instalamos las librerías de Python sin almacenar caché para que ocupe menos
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copiamos todo el código de nuestro proyecto a la carpeta /app del contenedor
COPY . .

# 6. Exponemos el puerto 8000 (el que usa Uvicorn por defecto)
EXPOSE 8000

# 7. Comando para lanzar la aplicación al arrancar el contenedor
CMD ["uvicorn", "main_facultad_2:app", "--host", "0.0.0.0", "--port", "8000", "--reload"] 
