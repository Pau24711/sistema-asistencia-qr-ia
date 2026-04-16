# Manual de Usuario – Sistema de Asistencia QR con Evaluación por IA

## 1. Introducción

Bienvenido al Sistema de Asistencia QR. Esta plataforma permite a los profesores gestionar la asistencia a clase mediante códigos QR dinámicos y a los alumnos registrarse, escanear QR y recibir evaluaciones automáticas de sus participaciones orales, con retroalimentación generada por inteligencia artificial.

El sistema es accesible desde cualquier navegador web, tanto en computadoras de escritorio como en dispositivos móviles.

## 2. Acceso al sistema

Abre tu navegador (Chrome, Firefox, Edge, Safari) y escribe la dirección proporcionada por el administrador (por ejemplo: `http://192.168.1.100:5000` o la URL pública del despliegue).

### 2.1 Pantalla de inicio de sesión

Verás una página con un formulario para ingresar tu correo electrónico y contraseña.

- Si ya tienes una cuenta, escribe tus credenciales y haz clic en **Ingresar**.
- Si no tienes cuenta, haz clic en **Crear cuenta** (enlace debajo del formulario) para registrarte.

![Pantalla de login]("C:/proyecto_asistencia_QR/documentacion/imágenes/Captura de pantalla 2026-04-16 121015.png")  


### 2.2 Recuperar contraseña

Si olvidaste tu contraseña:

1. Haz clic en el enlace **¿Olvidaste tu contraseña?**.
2. Ingresa tu correo electrónico y haz clic en **Continuar**.
3. Responde la pregunta de seguridad que configuraste al registrarte.
4. Si la respuesta es correcta, recibirás un enlace único (válido por 15 minutos). Haz clic en él.
5. En la nueva página, escribe tu nueva contraseña y confírmala.
6. Haz clic en **Actualizar contraseña**. Ya puedes iniciar sesión con la nueva clave.

## 3. Registro de nuevos usuarios

1. En la pantalla de inicio, haz clic en **Regístrate aquí**.
2. Completa el formulario:
   - **Nombre completo**
   - **Correo electrónico** (debe ser único)
   - **Rol**: Selecciona `Alumno` o `Profesor`.
   - **Código de profesor** (solo si elegiste profesor; solicita el código al administrador).
   - **Pregunta de seguridad** (elige una pregunta que solo tú sepas).
   - **Respuesta** (escríbela con cuidado, la usarás para recuperar tu contraseña).
   - **Contraseña** (mínimo 6 caracteres).
3. Haz clic en **Registrarse**.
4. Si todo es correcto, recibirás un mensaje de éxito y podrás iniciar sesión.

## 4. Uso del sistema para el profesor

Después de iniciar sesión como profesor, accederás al **Panel del profesor**.
![Panel del Profesor]("C:/proyecto_asistencia_QR/documentacion/imagenes/Panel_Profesor.png")  

### 4.1 Crear un curso

- En la sección **"Crear nuevo curso"**, escribe el **nombre** del curso y una **descripción** (opcional).
- Haz clic en **Crear curso**.
- El sistema generará automáticamente un **código de inscripción** (por ejemplo, `a1b2c3d4`). Este código deberás compartirlo con tus alumnos para que se inscriban.

### 4.2 Generar un código QR para una sesión

1. Localiza el curso en la lista **"Mis cursos"**.
2. Haz clic en **Generar QR para nueva sesión**.
3. En la ventana emergente, escribe un **título** para la sesión (ej. "Clase 1: Introducción") y la **duración en minutos** (el tiempo que el QR será válido).
4. Aparecerá un código QR y una URL para compartir.
5. Muestra el QR en una pantalla o imprímelo para que los alumnos lo escaneen con sus dispositivos.

### 4.3 Ver asistencias

- Dentro de cada curso, verás una lista de las sesiones generadas (las 5 más recientes).
- Cada sesión muestra una tabla con los alumnos que registraron asistencia y la fecha/hora.
- Si hay más de 5 sesiones, haz clic en **Ver todas las X sesiones** para consultar el historial completo.

### 4.4 Exportar reporte a Excel

- En el panel del profesor, desplázate hacia abajo y haz clic en el botón **Descargar Excel (Reporte completo)**.
- Se generará un archivo `.xlsx` que podrás abrir con Excel o LibreOffice. Contiene para cada alumno y día: si asistió, número de participaciones, última nota y retroalimentación.

## 5. Uso del sistema para el alumno

Después de iniciar sesión como alumno, accederás al **Panel del alumno**.
![Panel del Alumno]("C:/proyecto_asistencia_QR/documentacion/imagenes/Panel_alumno.png") 

### 5.1 Inscribirse a un curso

- Ve a la pestaña **"Mis Cursos"**.
- En la sección **"Inscribirse a un curso"**, escribe el **código de inscripción** que te proporcionó tu profesor.
- Haz clic en **Inscribirme**.
- El curso aparecerá en la lista **"Mis cursos"**.

### 5.2 Registrar asistencia mediante QR

1. Espera a que el profesor muestre el código QR en clase.
2. Abre la cámara de tu celular (o una aplicación lectora de QR) y escanea el código.
3. Si ya habías iniciado sesión en el navegador, la asistencia se registrará automáticamente y verás un mensaje de confirmación.
4. Si no habías iniciado sesión, el sistema te pedirá que lo hagas y luego registrará la asistencia.
5. **Nota**: Solo puedes registrar una asistencia por día para cada curso. Si intentas registrar dos veces el mismo día, el sistema lo rechazará.

### 5.3 Participar en clase

1. En el panel del alumno, ve a la pestaña **"Mis Participaciones"**.
2. En la sección **"Nueva participación"**, ingresa el **ID de la sesión** (pregunta al profesor cuál es el número de la sesión activa).
3. Escribe un resumen de tu intervención en el área de texto.
   - También puedes hacer clic en el botón **Hablar** para dictar tu participación (solo funciona en navegadores compatibles como Chrome, Edge o Safari).
4. Haz clic en **Evaluar con IA**.
5. En unos segundos, recibirás una **nota del 0 al 10** y una **retroalimentación** con lo que hiciste bien, lo que puedes mejorar y un consejo.
6. La participación quedará guardada en tu historial.

### 5.4 Ver historial de asistencias y participaciones

- En la pestaña **"Últimas Asistencias"** puedes ver las asistencias recientes (una por día). Haz clic en **Ver historial completo** para ver todas.
- En la pestaña **"Mis Participaciones"** se muestran tus últimas 5 participaciones. Haz clic en **Ver historial completo** para consultar todas las que has enviado, con sus notas y retroalimentaciones.

### 5.5 Ver detalle de un curso

- En la lista **"Mis cursos"**, haz clic en **Ver detalles** para acceder a una página con información del curso, tus asistencias en ese curso y un botón para **Ver todas las sesiones del curso** (con indicador de si asististe a cada una).

## 6. Recomendaciones generales

- **Para el profesor**: Revisa periódicamente el panel de control para llevar un seguimiento de la asistencia y el rendimiento de tus alumnos. Los reportes Excel te ayudarán a analizar los datos.
- **Para el alumno**: Aprovecha la retroalimentación de la IA para mejorar tus intervenciones. Participa con ideas claras, argumentos y ejemplos para obtener mejores notas.
- **Seguridad**: No compartas tu contraseña ni tu código de profesor. Si sospechas que alguien más la conoce, cámbiala usando la opción de recuperación.
- **Navegadores recomendados**: Chrome, Edge, Safari o Firefox (para la funcionalidad de voz se recomienda Chrome o Edge).

## 7. Solución de problemas comunes

| Problema | Posible solución |
|----------|------------------|
| No puedo iniciar sesión | Verifica que el correo y la contraseña sean correctos. Si los olvidaste, usa la recuperación. |
| El QR no registra mi asistencia | Asegúrate de estar inscrito en el curso. Si ya asististe hoy, el sistema solo permite una por día. |
| La IA no evalúa o tarda mucho | Puede ser problema de conexión a internet. Intenta nuevamente. El sistema tiene una simulación de respaldo. |
| El botón "Hablar" no funciona | Tu navegador no soporta reconocimiento de voz. Usa Chrome o Edge, o escribe manualmente. |
| El enlace de recuperación expiró | Solicita uno nuevo. Tienes 15 minutos para usarlo. |

## 8. Contacto y soporte

Para cualquier duda o incidencia, comunícate con el administrador del sistema o con tu profesor.

---

**Versión del documento:** 1.0  
**Fecha:** Abril 2026  
**Proyecto:** Sistema de Asistencia QR con Evaluación por IA