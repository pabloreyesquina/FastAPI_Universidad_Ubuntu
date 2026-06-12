// static/js/alumnos.js

// Funciones globales para controlar las ventanas flotantes
window.cerrarAlerta = function(idVentana, recargar) {
    const ventana = document.getElementById(idVentana);
    if (ventana) {
        ventana.style.display = 'none';
    }
    if (recargar) {
        window.location.reload();
    }
};

const formulario = document.getElementById("form_registro_alumno");

// BUENA PRÁCTICA: Aseguramos que el formulario existe en la página actual antes de colgarle el Listener
if (formulario) {
    formulario.addEventListener('submit', async (event) => {
        event.preventDefault();

        // Capturamos todos los campos del formulario
        const nif = document.getElementById('input-nif').value.trim();
        const nombre = document.getElementById('input-nombre').value.trim();
        const apellido = document.getElementById('input-apellido').value.trim();
        
        // Capturamos el apellido 2: si está vacío, le asignamos null para que no rompa la BD
        const apellido2Input = document.getElementById('input-apellido2').value.trim();
        const apellido2 = apellido2Input !== "" ? apellido2Input : null;

        const email = document.getElementById('input-email').value.trim();
        const fechaNacimiento = document.getElementById('input-fecha').value;
        const direccion = document.getElementById('input-direccion').value.trim();
        
        // CORREGIDO: Mapeo de variable de Código Postal según los estándares de tus inputs
        const cp = document.getElementById('input-cp').value.trim();
        const municipio = document.getElementById('input-municipio').value.trim();
        const provincia = document.getElementById('input-provincia').value.trim();

        // Construcción del objeto JSON EXACTO que espera recibir AlumnoCreate en Python
        const datosAlumno = {
            NIF: nif,             
            nombre: nombre,
            apellido1: apellido,   
            apellido2: apellido2, 
            email: email,
            fechaNacimiento: fechaNacimiento,
            direccion: direccion,
            codigoPostal: cp,               
            municipio: municipio,
            provincia: provincia
        };

        try {
            const respuesta = await fetch('/alumnos/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(datosAlumno)
            });

            if (respuesta.ok) {
                // Mostramos nuestra ventana de éxito retro en vez del alert nativo
                document.getElementById('texto-exito').innerText = "¡Éxito! Alumno registrado en MariaDB correctamente.";
                document.getElementById('alerta-retro-exito').style.display = 'block';
            } else {
                const datosError = await respuesta.json();
                let mensajeFinal = "";
                
                // Procesador inteligente de errores de validación de Pydantic/FastAPI
                if (datosError && Array.isArray(datosError.detail)) {
                    mensajeFinal = datosError.detail.map(err => {
                        const campoDefectuoso = err.loc[1] || "campo";
                        return `• ${campoDefectuoso}: ${err.msg}`;
                    }).join("\n");
                } else {
                    mensajeFinal = datosError.detail || "Error desconocido al procesar los datos.";
                }
                
                // Mostramos nuestra ventana de error retro
                document.getElementById('texto-error').innerText = mensajeFinal;
                document.getElementById('alerta-retro-error').style.display = 'block';
            }

        } catch (error) {
            console.error("Error de red:", error);
            document.getElementById('texto-error').innerText = "No se pudo establecer conexión con el servidor local.";
            document.getElementById('alerta-retro-error').style.display = 'block';
        }
    });
}