from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import secrets
import qrcode
from io import BytesIO
import base64
import pandas as pd
from dotenv import load_dotenv
import os
import socket
from collections import Counter

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'

db = SQLAlchemy(app)

# ------------------- MODELOS -------------------
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    rol = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    pregunta_seguridad = db.Column(db.String(200), nullable=True)
    respuesta_seguridad = db.Column(db.String(200), nullable=True)

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    profesor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    codigo_inscripcion = db.Column(db.String(10), unique=True)
    profesor = db.relationship('Usuario', backref='cursos_dictados')

class AlumnoCurso(db.Model):
    __tablename__ = 'alumno_curso'
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'))

class Sesion(db.Model):
    __tablename__ = 'sesiones'
    id = db.Column(db.Integer, primary_key=True)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'))
    titulo = db.Column(db.String(200), nullable=False)
    codigo_qr = db.Column(db.String(100), unique=True, nullable=False)
    expira = db.Column(db.DateTime, nullable=False)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

class Asistencia(db.Model):
    __tablename__ = 'asistencias'
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    sesion_id = db.Column(db.Integer, db.ForeignKey('sesiones.id'))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    sesion = db.relationship('Sesion', backref='asistencias')

class Participacion(db.Model):
    __tablename__ = 'participaciones'
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    sesion_id = db.Column(db.Integer, db.ForeignKey('sesiones.id'))
    texto = db.Column(db.Text, nullable=False)
    nota = db.Column(db.Float)
    retroalimentacion = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# ------------------- FUNCIONES AUXILIARES -------------------
def evaluar_simulacion(texto):
    """Evaluación cualitativa con detección de ruido y análisis"""
    texto_original = texto
    texto_limpio = texto.lower().strip()
    
    # Detección de ruido (texto sin sentido)
    if len(texto_limpio) < 10:
        return 1.0, "✅ Nada que evaluar: tu participación es demasiado breve.\n⚠️ Escribe al menos un par de oraciones con contenido.\n💡 Consejo: Explica tu idea con claridad y ejemplos."
    
    # Repetición excesiva de la misma palabra
    palabras = texto_limpio.split()
    if palabras:
        freq = Counter(palabras)
        palabra_comun, count = freq.most_common(1)[0]
        if count / len(palabras) > 0.6 and len(palabras) > 3:
            return 2.0, f"✅ Detecté que repites '{palabra_comun}' muchas veces.\n⚠️ Participación repetitiva, aporta ideas diferentes.\n💡 Consejo: Varía tu vocabulario y añade argumentos nuevos."
    
    # Demasiados caracteres no alfabéticos
    letras = sum(c.isalpha() for c in texto_limpio)
    if letras / len(texto_limpio) < 0.5 and len(texto_limpio) > 5:
        return 2.5, "✅ Hay muchos símbolos o números.\n⚠️ Tu participación es confusa, usa palabras.\n💡 Consejo: Redacta oraciones completas."
    
    # Evaluación normal (participación con sentido)
    nota = 5.0
    retro = ""
    
    # Longitud
    if len(texto_limpio) < 30:
        nota -= 1.5
        retro += "Participación breve. "
    elif len(texto_limpio) > 150:
        nota += 1.0
        retro += "Muy completo. "
    else:
        nota += 0.5
        retro += "Extensión adecuada. "
    
    # Argumentos y ejemplos
    palabras_clave = ['porque', 'ya que', 'ejemplo', 'como', 'además', 'también', 'conclusión', 'argumento', 'considero']
    aciertos = sum(1 for p in palabras_clave if p in texto_limpio)
    nota += min(aciertos * 0.5, 2.0)
    if aciertos >= 2:
        retro += "Buen uso de argumentos. "
    elif aciertos == 1:
        retro += "Algún argumento, pero puedes profundizar. "
    else:
        retro += "Faltan argumentos o ejemplos. "
    
    # Vocabulario técnico (opcional)
    tecnicas = ['código', 'función', 'variable', 'algoritmo', 'dato', 'estructura', 'clase']
    tecnicas_usadas = sum(1 for t in tecnicas if t in texto_limpio)
    nota += min(tecnicas_usadas * 0.5, 1.5)
    if tecnicas_usadas >= 2:
        retro += "Buen vocabulario técnico. "
    elif tecnicas_usadas == 1:
        retro += "Algún término técnico, pero puedes más. "
    
    # Estructura (puntuación)
    if '.' in texto_original or ';' in texto_original:
        nota += 0.5
        retro += "Estructura clara. "
    
    # Ajuste final
    nota = max(0.0, min(10.0, round(nota, 1)))
    
    # Retroalimentación cualitativa
    if nota >= 8:
        retro = f"✅ ¡Excelente participación! Nota: {nota}/10\n✅ {retro}\n💡 Sigue así."
    elif nota >= 6:
        retro = f"✅ Buena participación. Nota: {nota}/10\n⚠️ {retro}\n💡 Puedes mejorar añadiendo más ejemplos."
    elif nota >= 4:
        retro = f"✅ Participación aceptable. Nota: {nota}/10\n⚠️ {retro}\n💡 Trabaja en la claridad y los argumentos."
    else:
        retro = f"✅ Participación insuficiente. Nota: {nota}/10\n⚠️ {retro}\n💡 Intenta expresar tus ideas con mayor desarrollo."
    
    return nota, retro

# ------------------- RUTAS -------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']
    user = Usuario.query.filter_by(email=email).first()
    if user and check_password_hash(user.password, password):
        session['user_id'] = user.id
        session['rol'] = user.rol
        session['nombre'] = user.nombre
        if 'token_pendiente' in session:
            token = session.pop('token_pendiente')
            return redirect(url_for('registrar_asistencia', token=token))
        if user.rol == 'profesor':
            return redirect(url_for('profesor_dashboard'))
        else:
            return redirect(url_for('alumno_dashboard'))
    else:
        flash('Credenciales incorrectas. Verifica tu correo y contraseña.', 'danger')
        return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ---------------- Recuperación de contraseña ----------------
@app.route('/olvide-contrasena')
def olvide_contrasena():
    return render_template('olvide_contrasena.html')

@app.route('/recuperar-paso1', methods=['POST'])
def recuperar_paso1():
    email = request.form['email']
    user = Usuario.query.filter_by(email=email).first()
    if not user:
        flash('Correo no registrado', 'error')
        return redirect(url_for('olvide_contrasena'))
    session['reset_email'] = email
    return render_template('pregunta_seguridad.html', pregunta=user.pregunta_seguridad)

@app.route('/recuperar-paso2', methods=['POST'])
def recuperar_paso2():
    email = session.get('reset_email')
    if not email:
        return redirect(url_for('olvide_contrasena'))
    user = Usuario.query.filter_by(email=email).first()
    if not user:
        return redirect(url_for('olvide_contrasena'))
    respuesta_ingresada = request.form['respuesta'].lower().strip()
    if check_password_hash(user.respuesta_seguridad, respuesta_ingresada):
        token = secrets.token_urlsafe(32)
        session['reset_token'] = token
        session['reset_token_expira'] = (datetime.now() + timedelta(minutes=15)).isoformat()
        reset_url = url_for('restablecer_contrasena', token=token, _external=True)
        return render_template('mostrar_enlace.html', reset_url=reset_url)
    else:
        flash('Respuesta incorrecta', 'error')
        return redirect(url_for('olvide_contrasena'))

@app.route('/restablecer/<token>', methods=['GET', 'POST'])
def restablecer_contrasena(token):
    if session.get('reset_token') != token:
        flash('Enlace inválido o expirado', 'error')
        return redirect(url_for('olvide_contrasena'))
    expira = datetime.fromisoformat(session.get('reset_token_expira', '2000-01-01'))
    if datetime.now() > expira:
        flash('El enlace ha expirado. Solicita uno nuevo.', 'error')
        return redirect(url_for('olvide_contrasena'))
    if request.method == 'GET':
        return render_template('restablecer.html', token=token)
    else:
        nueva_pass = request.form['password']
        confirm = request.form['confirm_password']
        if nueva_pass != confirm:
            flash('Las contraseñas no coinciden', 'error')
            return redirect(url_for('restablecer_contrasena', token=token))
        email = session['reset_email']
        user = Usuario.query.filter_by(email=email).first()
        if user:
            user.password = generate_password_hash(nueva_pass)
            db.session.commit()
            session.pop('reset_token', None)
            session.pop('reset_token_expira', None)
            session.pop('reset_email', None)
            flash('Contraseña actualizada. Inicia sesión.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Usuario no encontrado', 'error')
            return redirect(url_for('olvide_contrasena'))

# ---------------- Registro ----------------
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'GET':
        return render_template('register.html')
    
    nombre = request.form['nombre']
    email = request.form['email']
    rol = request.form['rol']
    password = request.form['password']
    pregunta = request.form['pregunta_seguridad']
    respuesta = request.form['respuesta_seguridad']
    codigo_profesor = request.form.get('codigo_profesor', '')
    
    existe = Usuario.query.filter_by(email=email).first()
    if existe:
        flash('El correo electrónico ya está registrado', 'error')
        return redirect(url_for('registro'))
    
    # Validar código de profesor
    if rol == 'profesor':
        codigo_correcto = os.getenv('CODIGO_PROFESOR', 'escuela2025')
        if codigo_profesor != codigo_correcto:
            flash('Código de profesor incorrecto. Serás registrado como alumno.', 'warning')
            rol = 'alumno'
    
    hashed_password = generate_password_hash(password)
    hashed_respuesta = generate_password_hash(respuesta.lower().strip())
    nuevo_usuario = Usuario(
        nombre=nombre, email=email, rol=rol, password=hashed_password,
        pregunta_seguridad=pregunta, respuesta_seguridad=hashed_respuesta
    )
    db.session.add(nuevo_usuario)
    db.session.commit()
    flash('Registro exitoso. Ahora puedes iniciar sesión.', 'success')
    return redirect(url_for('index'))

# ---------------- PROFESOR ----------------
@app.route('/profesor')
def profesor_dashboard():
    if 'user_id' not in session or session['rol'] != 'profesor':
        return redirect(url_for('index'))
    cursos = Curso.query.filter_by(profesor_id=session['user_id']).all()
    cursos_data = []
    for curso in cursos:
        todas_sesiones = Sesion.query.filter_by(curso_id=curso.id).order_by(Sesion.creado_en.desc()).all()
        sesiones_recientes = todas_sesiones[:5]
        sesiones_data = []
        for sesion in sesiones_recientes:
            asistencias = db.session.query(Asistencia, Usuario).join(Usuario, Asistencia.alumno_id == Usuario.id).filter(Asistencia.sesion_id == sesion.id).all()
            asistentes = [{'nombre': a.Usuario.nombre, 'timestamp': a.Asistencia.timestamp} for a in asistencias]
            sesiones_data.append({
                'id': sesion.id,
                'titulo': sesion.titulo,
                'fecha': sesion.creado_en,
                'asistentes': asistentes
            })
        cursos_data.append({
            'id': curso.id,
            'nombre': curso.nombre,
            'codigo': curso.codigo_inscripcion,
            'sesiones': sesiones_data,
            'total_sesiones': len(todas_sesiones),
            'tiene_mas_sesiones': len(todas_sesiones) > 5
        })
    return render_template('profesor_dashboard.html', nombre=session['nombre'], cursos=cursos_data)

@app.route('/crear_curso', methods=['POST'])
def crear_curso():
    if session.get('rol') != 'profesor':
        return "No autorizado", 403
    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    codigo = secrets.token_hex(4)
    curso = Curso(nombre=nombre, descripcion=descripcion, profesor_id=session['user_id'], codigo_inscripcion=codigo)
    db.session.add(curso)
    db.session.commit()
    return redirect(url_for('profesor_dashboard'))

@app.route('/crear_sesion', methods=['POST'])
def crear_sesion():
    if session.get('rol') != 'profesor':
        return jsonify({'error': 'No autorizado'}), 403
    curso_id = request.form['curso_id']
    titulo = request.form['titulo']
    duracion = int(request.form.get('duracion', 15))
    codigo = secrets.token_urlsafe(16)
    expira = datetime.now() + timedelta(minutes=duracion)
    sesion = Sesion(curso_id=curso_id, titulo=titulo, codigo_qr=codigo, expira=expira)
    db.session.add(sesion)
    db.session.commit()
    ip_local = socket.gethostbyname(socket.gethostname())
    qr_url = f"http://{ip_local}:5000/registrar_asistencia?token={codigo}"
    qr_img = qrcode.make(qr_url)
    buffered = BytesIO()
    qr_img.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()
    return jsonify({'qr_base64': qr_base64, 'codigo': codigo, 'expira': expira.isoformat()})

@app.route('/curso/<int:curso_id>/sesiones')
def historial_sesiones(curso_id):
    if 'user_id' not in session or session['rol'] != 'profesor':
        return redirect(url_for('index'))
    curso = Curso.query.get_or_404(curso_id)
    if curso.profesor_id != session['user_id']:
        return "No autorizado", 403
    sesiones = Sesion.query.filter_by(curso_id=curso.id).order_by(Sesion.creado_en.desc()).all()
    sesiones_data = []
    for sesion in sesiones:
        asistencias = db.session.query(Asistencia, Usuario).join(Usuario, Asistencia.alumno_id == Usuario.id).filter(Asistencia.sesion_id == sesion.id).all()
        asistentes = [{'nombre': a.Usuario.nombre, 'timestamp': a.Asistencia.timestamp} for a in asistencias]
        sesiones_data.append({
            'id': sesion.id,
            'titulo': sesion.titulo,
            'fecha': sesion.creado_en,
            'asistentes': asistentes
        })
    return render_template('historial_sesiones.html', curso=curso, sesiones=sesiones_data)

# ---------------- ALUMNO ----------------
@app.route('/alumno')
def alumno_dashboard():
    if 'user_id' not in session or session['rol'] != 'alumno':
        return redirect(url_for('index'))
    alumno_id = session['user_id']
    cursos = db.session.query(Curso).join(AlumnoCurso, Curso.id == AlumnoCurso.curso_id).filter(AlumnoCurso.alumno_id == alumno_id).all()
    asistencias_recientes = db.session.query(Asistencia, Sesion, Curso).join(Sesion, Asistencia.sesion_id == Sesion.id).join(Curso, Sesion.curso_id == Curso.id).filter(Asistencia.alumno_id == alumno_id).order_by(Asistencia.timestamp.desc()).limit(10).all()
    asistencias_data = [{'fecha': a.Asistencia.timestamp, 'curso_nombre': a.Curso.nombre, 'sesion_titulo': a.Sesion.titulo} for a in asistencias_recientes]
    participaciones_recientes = Participacion.query.filter_by(alumno_id=alumno_id).order_by(Participacion.timestamp.desc()).limit(5).all()
    participaciones_data = [{
        'fecha': p.timestamp,
        'sesion_titulo': Sesion.query.get(p.sesion_id).titulo,
        'texto': p.texto,
        'nota': p.nota,
        'retroalimentacion': p.retroalimentacion
    } for p in participaciones_recientes]
    total_asistencias = Asistencia.query.filter_by(alumno_id=alumno_id).count()
    notas = [p.nota for p in Participacion.query.filter_by(alumno_id=alumno_id).all() if p.nota is not None]
    promedio_notas = sum(notas)/len(notas) if notas else None
    return render_template('alumno_dashboard.html', nombre=session['nombre'], cursos=cursos,
                          asistencias_recientes=asistencias_data,
                          participaciones_recientes=participaciones_data,
                          total_asistencias=total_asistencias, promedio_notas=promedio_notas)

@app.route('/alumno/asistencias')
def alumno_historial_asistencias():
    if 'user_id' not in session or session['rol'] != 'alumno':
        return redirect(url_for('index'))
    alumno_id = session['user_id']
    asistencias = db.session.query(Asistencia, Sesion, Curso).join(Sesion, Asistencia.sesion_id == Sesion.id).join(Curso, Sesion.curso_id == Curso.id).filter(Asistencia.alumno_id == alumno_id).order_by(Asistencia.timestamp.desc()).all()
    return render_template('alumno_historial_asistencias.html', asistencias=asistencias)

@app.route('/alumno/participaciones')
def alumno_historial_participaciones():
    if 'user_id' not in session or session['rol'] != 'alumno':
        return redirect(url_for('index'))
    alumno_id = session['user_id']
    participaciones = Participacion.query.filter_by(alumno_id=alumno_id).order_by(Participacion.timestamp.desc()).all()
    for p in participaciones:
        sesion = Sesion.query.get(p.sesion_id)
        p.sesion_titulo = sesion.titulo if sesion else 'Sesión eliminada'
    return render_template('alumno_historial_participaciones.html', participaciones=participaciones)

@app.route('/alumno/curso/<int:curso_id>')
def alumno_curso_detalle(curso_id):
    if 'user_id' not in session or session['rol'] != 'alumno':
        return redirect(url_for('index'))
    curso = Curso.query.get_or_404(curso_id)
    inscrito = AlumnoCurso.query.filter_by(alumno_id=session['user_id'], curso_id=curso_id).first()
    if not inscrito:
        return "No estás inscrito en este curso", 403
    sesiones = Sesion.query.filter_by(curso_id=curso_id).order_by(Sesion.creado_en.desc()).all()
    asistencias = Asistencia.query.join(Sesion).filter(Sesion.curso_id == curso_id, Asistencia.alumno_id == session['user_id']).all()
    return render_template('alumno_curso_detalle.html', curso=curso, sesiones=sesiones, asistencias=asistencias)

@app.route('/inscribirse', methods=['POST'])
def inscribirse():
    if session.get('rol') != 'alumno':
        return "No autorizado", 403
    codigo = request.form['codigo']
    curso = Curso.query.filter_by(codigo_inscripcion=codigo).first()
    if not curso:
        return "Código inválido", 400
    existe = AlumnoCurso.query.filter_by(alumno_id=session['user_id'], curso_id=curso.id).first()
    if existe:
        return "Ya estás inscrito", 400
    inscripcion = AlumnoCurso(alumno_id=session['user_id'], curso_id=curso.id)
    db.session.add(inscripcion)
    db.session.commit()
    return redirect(url_for('alumno_dashboard'))

@app.route('/alumno/curso/<int:curso_id>/sesiones')
def alumno_sesiones_curso(curso_id):
    if 'user_id' not in session or session['rol'] != 'alumno':
        return redirect(url_for('index'))
    curso = Curso.query.get_or_404(curso_id)
    inscrito = AlumnoCurso.query.filter_by(alumno_id=session['user_id'], curso_id=curso_id).first()
    if not inscrito:
        return "No estás inscrito en este curso", 403
    sesiones = Sesion.query.filter_by(curso_id=curso_id).order_by(Sesion.creado_en.desc()).all()
    asistencias_alumno = {a.sesion_id for a in Asistencia.query.filter_by(alumno_id=session['user_id']).join(Sesion).filter(Sesion.curso_id == curso_id).all()}
    for sesion in sesiones:
        sesion.asistio = sesion.id in asistencias_alumno
    return render_template('alumno_sesiones_curso.html', curso=curso, sesiones=sesiones)

# ---------------- ASISTENCIA ----------------
@app.route('/registrar_asistencia')
def registrar_asistencia():
    token = request.args.get('token')
    if not token:
        return "Token no proporcionado", 400
    sesion = Sesion.query.filter(Sesion.codigo_qr == token, Sesion.expira > datetime.now()).first()
    if not sesion:
        return "QR inválido o expirado", 400
    if 'user_id' not in session:
        session['token_pendiente'] = token
        return redirect(url_for('index'))
    alumno_id = session['user_id']
    inscrito = AlumnoCurso.query.filter_by(alumno_id=alumno_id, curso_id=sesion.curso_id).first()
    if not inscrito:
        return "No estás inscrito en este curso", 403
    from datetime import date
    hoy_str = date.today().isoformat()
    asistencia_hoy = Asistencia.query.join(Sesion).filter(
        Asistencia.alumno_id == alumno_id,
        Sesion.curso_id == sesion.curso_id,
        Asistencia.timestamp.like(f"{hoy_str}%")
    ).first()
    if asistencia_hoy:
        return "Ya registraste asistencia hoy para este curso. Solo se permite una por día.", 400
    ya = Asistencia.query.filter_by(alumno_id=alumno_id, sesion_id=sesion.id).first()
    if ya:
        return "Ya registraste asistencia para esta sesión", 400
    asistencia = Asistencia(alumno_id=alumno_id, sesion_id=sesion.id)
    db.session.add(asistencia)
    db.session.commit()
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Asistencia Registrada</title>
        <meta http-equiv="refresh" content="10;url=/" />
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; background: #4CAF50; margin: 0; padding: 20px; text-align: center; color: white; }
            .card { background: white; color: #333; border-radius: 10px; padding: 30px; max-width: 400px; margin: 50px auto; box-shadow: 0 4px 8px rgba(0,0,0,0.2); }
            .check { font-size: 60px; margin-bottom: 10px; }
            .btn { background: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 15px; }
        </style>
    </head>
    <body>
        <div class="card"><div class="check">✓</div><h2>¡Asistencia Registrada!</h2><p>Tu asistencia ha sido registrada correctamente.</p><a href="/" class="btn">Ir al inicio</a><p><small>Redirigiendo en 10 segundos...</small></p></div>
    </body>
    </html>
    '''

# ---------------- PARTICIPACIÓN CON IA (SIMULACIÓN) ----------------
@app.route('/enviar_participacion', methods=['POST'])
def enviar_participacion():
    if session.get('rol') != 'alumno':
        return jsonify({'error': 'No autorizado'}), 403
    texto = request.form['texto']
    sesion_id = request.form['sesion_id']
    sesion = Sesion.query.get(sesion_id)
    if not sesion:
        return jsonify({'error': 'Sesión no válida'}), 400
    inscrito = AlumnoCurso.query.filter_by(alumno_id=session['user_id'], curso_id=sesion.curso_id).first()
    if not inscrito:
        return jsonify({'error': 'No inscrito en este curso'}), 403

    # Evaluación con simulación mejorada (siempre disponible)
    nota, retro = evaluar_simulacion(texto)

    participacion = Participacion(
        alumno_id=session['user_id'],
        sesion_id=sesion_id,
        texto=texto,
        nota=nota,
        retroalimentacion=retro
    )
    db.session.add(participacion)
    db.session.commit()
    return jsonify({'nota': nota, 'retroalimentacion': retro})

# ---------------- REPORTE EXCEL ----------------
@app.route('/exportar_excel')
def exportar_excel():
    if session.get('rol') != 'profesor':
        return "No autorizado", 403
    profesor_id = session['user_id']
    cursos = Curso.query.filter_by(profesor_id=profesor_id).all()
    cursos_ids = [curso.id for curso in cursos]
    if not cursos_ids:
        df = pd.DataFrame(columns=['Alumno', 'Curso', 'Fecha', 'Asistió', 'N° Participaciones', 'Última Nota', 'Retroalimentación'])
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Reporte', index=False)
        output.seek(0)
        return send_file(output, download_name='reporte_asistencia.xlsx', as_attachment=True)
    from sqlalchemy import func
    fechas_sesiones = db.session.query(func.date(Sesion.creado_en).label('fecha')).filter(Sesion.curso_id.in_(cursos_ids)).distinct().all()
    fechas = [f[0] for f in fechas_sesiones]
    if not fechas:
        df = pd.DataFrame(columns=['Alumno', 'Curso', 'Fecha', 'Asistió', 'N° Participaciones', 'Última Nota', 'Retroalimentación'])
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Reporte', index=False)
        output.seek(0)
        return send_file(output, download_name='reporte_asistencia.xlsx', as_attachment=True)
    alumnos = db.session.query(Usuario).join(AlumnoCurso, AlumnoCurso.alumno_id == Usuario.id).filter(AlumnoCurso.curso_id.in_(cursos_ids), Usuario.rol == 'alumno').distinct().all()
    filas = []
    for alumno in alumnos:
        for fecha in fechas:
            asistencia = Asistencia.query.join(Sesion).filter(Asistencia.alumno_id == alumno.id, Sesion.curso_id.in_(cursos_ids), func.date(Asistencia.timestamp) == fecha).first()
            asistio = 'Sí' if asistencia else 'No'
            participaciones = Participacion.query.join(Sesion).filter(Participacion.alumno_id == alumno.id, Sesion.curso_id.in_(cursos_ids), func.date(Participacion.timestamp) == fecha).all()
            num_participaciones = len(participaciones)
            if participaciones:
                ultima = max(participaciones, key=lambda p: p.timestamp)
                ultima_nota = ultima.nota
                ultima_retro = ultima.retroalimentacion
            else:
                ultima_nota = ''
                ultima_retro = ''
            curso_con_sesion = Curso.query.join(Sesion).filter(Curso.profesor_id == profesor_id, func.date(Sesion.creado_en) == fecha).first()
            curso_nombre = curso_con_sesion.nombre if curso_con_sesion else 'Varios'
            filas.append({
                'Alumno': alumno.nombre,
                'Curso': curso_nombre,
                'Fecha': fecha,
                'Asistió': asistio,
                'N° Participaciones': num_participaciones,
                'Última Nota': ultima_nota,
                'Retroalimentación': ultima_retro
            })
    df = pd.DataFrame(filas)
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Reporte por día', index=False)
    output.seek(0)
    return send_file(output, download_name='reporte_asistencia_por_dia.xlsx', as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)