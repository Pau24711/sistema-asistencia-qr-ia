# Manual Técnico – Sistema de Asistencia QR con Evaluación por IA

## 1. Introducción

Este documento describe la arquitectura, decisiones de diseño, dependencias, configuración y aspectos técnicos del sistema de asistencia mediante códigos QR con evaluación automática de participaciones a través de inteligencia artificial (IA). El proyecto está desarrollado en Python con el microframework Flask, utiliza SQLite/PostgreSQL como base de datos y puede integrarse con la API de Groq para evaluación real (o usar una simulación basada en reglas).

## 2. Arquitectura del sistema

El sistema sigue una arquitectura cliente-servidor típica de aplicaciones web:

- **Cliente**: Navegador web (PC o móvil). Se comunican mediante peticiones HTTP.
- **Servidor**: Aplicación Flask que maneja las rutas, la lógica de negocio, la autenticación, el acceso a la base de datos y la comunicación con la API de IA.
- **Base de datos**: Por defecto SQLite (archivo `asistencia.db`), con soporte para PostgreSQL mediante cambio de URL en `.env`.
- **IA**: Opcionalmente se conecta a la API de Groq (modelo `llama3-70b-8192`) para evaluar las participaciones de los alumnos.

### Diagrama de componentes (textual)
[Usuario (PC/Móvil)] <--HTTP--> [Flask (app.py)]
|
|-- SQLAlchemy --> [Base de datos (SQLite/PostgreSQL)]
|
|-- Groq API --> [Modelo IA (llama3)]
|
|-- QR (qrcode) --> [Imagen QR en base64]


## 3. Estructura del código fuente

El repositorio se organiza de la siguiente manera:
/
├── .gitignore
├── README.md
├── /codigo_fuente (o /src)
│ ├── app.py
│ ├── requirements.txt
│ ├── .env (no se sube, se incluye plantilla)
│ ├── /templates
│ │ ├── index.html
│ │ ├── register.html
│ │ ├── alumno_dashboard.html
│ │ ├── profesor_dashboard.html
│ │ ├── alumno_curso_detalle.html
│ │ ├── alumno_sesiones_curso.html
│ │ ├── alumno_historial_asistencias.html
│ │ ├── alumno_historial_participaciones.html
│ │ ├── historial_sesiones.html
│ │ ├── olvide_contrasena.html
│ │ ├── pregunta_seguridad.html
│ │ ├── mostrar_enlace.html
│ │ └── restablecer.html
│ └── /static (opcional)
├── /documentacion
│ ├── MANUAL_TECNICO.md (este archivo)
│ ├── MANUAL_USUARIO.md
│ └── INFORME_FINAL.pdf
├── /datos
│ └── README.txt
└── /releases


## 4. Decisiones de diseño

- **Framework Flask**: Se eligió por su ligereza, facilidad de aprendizaje y amplia comunidad. Permite un desarrollo rápido y es adecuado para proyectos de tamaño medio como este.
- **Base de datos SQLite por defecto**: Permite pruebas locales sin necesidad de servidor adicional. Se puede migrar a PostgreSQL para producción sin cambios en el código, solo modificando `DATABASE_URL`.
- **Autenticación con sesiones**: Se utilizan las sesiones nativas de Flask combinadas con `werkzeug.security` para hashear contraseñas. Se implementó recuperación de contraseña mediante pregunta de seguridad (sin correo) para simplificar.
- **Generación de QR**: Se usa la librería `qrcode`. Los códigos QR contienen un token único por sesión, que expira después de un tiempo configurable (por defecto 15 minutos). Esto evita reutilización indebida.
- **Evaluación de participaciones**:
  - Por defecto, el sistema incluye una simulación basada en reglas (longitud, palabras clave, vocabulario técnico, etc.). Es útil cuando no hay conexión a internet o cuando la API de IA falla.
  - Opcionalmente, se puede integrar la API de Groq (gratuita) para obtener evaluaciones más ricas y realistas. Se eligió Groq por su velocidad, modelo de alta calidad y plan gratuito generoso.
- **Reportes en Excel**: Se usa `pandas` y `openpyxl` para generar archivos `.xlsx` con las asistencias agrupadas por día, evitando redundancias.
- **Interfaz responsiva**: Se emplea Bootstrap 5 y Font Awesome para garantizar una experiencia de usuario consistente en dispositivos móviles y de escritorio.

## 5. Dependencias principales

Las dependencias están listadas en `requirements.txt`. Las más importantes son:

| Paquete | Versión | Propósito |
|---------|---------|-----------|
| Flask | 2.3.3 | Framework web |
| Flask-SQLAlchemy | 3.1.1 | ORM para base de datos |
| Werkzeug | 2.3.0 | Hasheo de contraseñas y utilidades |
| qrcode | 7.4.2 | Generación de códigos QR |
| Pillow | 10.3.0 | Procesamiento de imágenes para QR |
| pandas | 2.1.1 | Manipulación de datos para reportes Excel |
| openpyxl | 3.1.2 | Escritura de archivos Excel |
| python-dotenv | 1.0.0 | Carga de variables de entorno |
| groq | (última) | Cliente para API de Groq (opcional) |

## 6. Configuración del entorno

El sistema requiere un archivo `.env` en la raíz de la carpeta `codigo_fuente` con las siguientes variables:

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `SECRET_KEY` | Clave secreta para las sesiones de Flask. | `una_clave_muy_secreta` |
| `DATABASE_URL` | Cadena de conexión a la base de datos. | `sqlite:///asistencia.db` (o cadena PostgreSQL) |
| `CODIGO_PROFESOR` | Código que deben ingresar los usuarios para registrarse como profesor. | `escuela2025` |
| `GROQ_API_KEY` | (Opcional) Clave API de Groq para evaluación real. | `gsk_...` |

**Nota**: No se debe subir el archivo `.env` al repositorio. Se incluye un `.env.example` con las variables vacías como plantilla.

## 7. Modelos de base de datos

### 7.1 Usuario
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK |
| nombre | String | Nombre completo |
| email | String | Único, para login |
| rol | String | `profesor` o `alumno` |
| password | String | Hash de la contraseña |
| pregunta_seguridad | String | Pregunta para recuperar contraseña |
| respuesta_seguridad | String | Hash de la respuesta |

### 7.2 Curso
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK |
| nombre | String | Nombre del curso |
| descripcion | Text | Descripción opcional |
| profesor_id | Integer | FK a Usuario (profesor) |
| codigo_inscripcion | String | Código único para que los alumnos se inscriban |

### 7.3 AlumnoCurso (relación muchos a muchos)
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK |
| alumno_id | Integer | FK a Usuario (alumno) |
| curso_id | Integer | FK a Curso |

### 7.4 Sesion
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK |
| curso_id | Integer | FK a Curso |
| titulo | String | Título de la sesión |
| codigo_qr | String | Token único para el QR |
| expira | DateTime | Fecha de expiración del QR |
| creado_en | DateTime | Fecha de creación de la sesión |

### 7.5 Asistencia
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK |
| alumno_id | Integer | FK a Usuario (alumno) |
| sesion_id | Integer | FK a Sesion |
| timestamp | DateTime | Momento del registro de asistencia |

### 7.6 Participacion
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK |
| alumno_id | Integer | FK a Usuario (alumno) |
| sesion_id | Integer | FK a Sesion |
| texto | Text | Contenido de la participación |
| nota | Float | Nota asignada (0-10) |
| retroalimentacion | Text | Retroalimentación de la IA |
| timestamp | DateTime | Momento de envío |

## 8. Funcionamiento de los módulos principales

### 8.1 Autenticación y registro
- Las contraseñas se guardan hasheadas con `generate_password_hash`.
- Al registrarse, si el usuario elige "profesor", se valida el código de profesor (variable de entorno `CODIGO_PROFESOR`). Si es incorrecto, se le asigna rol `alumno`.
- La recuperación de contraseña utiliza una pregunta de seguridad. La respuesta se guarda hasheada y se compara en minúsculas.

### 8.2 Gestión de cursos y sesiones
- Los profesores crean cursos y generan sesiones con duración configurable.
- Cada sesión tiene un token único (`secrets.token_urlsafe(16)`) que se incrusta en la URL del QR.
- La expiración se calcula con `datetime.now() + timedelta(minutes=duracion)`.

### 8.3 Registro de asistencia por QR
- El alumno escanea el QR, lo que abre la URL `/registrar_asistencia?token=...`.
- Si no ha iniciado sesión, se guarda el token en la sesión y se redirige al login. Después del login, se procesa el token pendiente.
- Se verifica que el alumno esté inscrito en el curso y que no haya registrado asistencia en el mismo día (control con `like(f"{hoy_str}%")`).
- Se crea un registro en la tabla `Asistencia`.

### 8.4 Evaluación de participaciones
- **Simulación (por defecto)**: Analiza longitud, palabras clave, vocabulario técnico y puntuación. Devuelve nota y retroalimentación cualitativa.
- **Groq (opcional)**: Se envía un prompt estructurado al modelo `llama3-70b-8192`. Se espera un JSON con `nota`, `aspectos_positivos`, `aspectos_mejorar`, `retroalimentacion`. La respuesta se parsea y se muestra al alumno.

### 8.5 Reportes Excel
- Se agrupan las asistencias por día para cada alumno.
- Se calcula el número de participaciones y la última nota del día.
- Se genera un archivo `.xlsx` con pandas y se envía como descarga.

## 9. Seguridad

- **Contraseñas**: Hasheadas con `generate_password_hash` (bcrypt).
- **Sesiones**: Se configura `SESSION_PERMANENT = False` para que expiren al cerrar el navegador.
- **Token de restablecimiento**: Se genera con `secrets.token_urlsafe(32)` y expira en 15 minutos.
- **Inyección SQL**: SQLAlchemy previene inyección mediante consultas parametrizadas.
- **XSS**: Los templates de Flask escapan automáticamente el contenido, aunque se debe evitar el uso de `|safe` no controlado.
- **Claves API**: Se almacenan en `.env`, fuera del repositorio.

## 10. Configuración para producción

- **Servidor WSGI**: Se recomienda usar Gunicorn (en Linux) o Waitress (en Windows). Ejemplo con Gunicorn:
  ```bash
  gunicorn --bind 0.0.0.0:8000 app:app