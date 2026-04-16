from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///asistencia.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Definir modelo aquí (copia exacta del modelo Usuario de app.py)
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    rol = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    pregunta_seguridad = db.Column(db.String(200), nullable=True)
    respuesta_seguridad = db.Column(db.String(200), nullable=True)

# Crear tablas
with app.app_context():
    db.create_all()
    print("Tablas creadas")

    # Insertar usuarios de prueba
    if not Usuario.query.filter_by(email='profe@demo.com').first():
        profe = Usuario(
            nombre='Profesor Demo',
            email='profe@demo.com',
            rol='profesor',
            password=generate_password_hash('1234'),
            pregunta_seguridad='¿Color favorito?',
            respuesta_seguridad=generate_password_hash('azul')
        )
        db.session.add(profe)
    if not Usuario.query.filter_by(email='alumno@demo.com').first():
        alumno = Usuario(
            nombre='Alumno Demo',
            email='alumno@demo.com',
            rol='alumno',
            password=generate_password_hash('1234'),
            pregunta_seguridad='¿Mascota?',
            respuesta_seguridad=generate_password_hash('perro')
        )
        db.session.add(alumno)
    db.session.commit()
    print("Usuarios de prueba insertados")