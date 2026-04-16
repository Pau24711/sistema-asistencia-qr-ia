from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///asistencia.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Definir TODOS los modelos (copia exacta de app.py)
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

# Crear todas las tablas
with app.app_context():
    db.drop_all()   # Elimina todas las tablas si existen
    db.create_all() # Las crea de nuevo con la estructura actualizada
    print("Tablas recreadas correctamente")

    # Insertar usuarios de prueba
    profe = Usuario(
        nombre='Profesor Demo',
        email='profe@demo.com',
        rol='profesor',
        password=generate_password_hash('1234'),
        pregunta_seguridad='¿Color favorito?',
        respuesta_seguridad=generate_password_hash('azul')
    )
    alumno = Usuario(
        nombre='Alumno Demo',
        email='alumno@demo.com',
        rol='alumno',
        password=generate_password_hash('1234'),
        pregunta_seguridad='¿Mascota?',
        respuesta_seguridad=generate_password_hash('perro')
    )
    db.session.add(profe)
    db.session.add(alumno)
    db.session.commit()
    print("Usuarios de prueba insertados")