from app import app, db
from werkzeug.security import generate_password_hash

with app.app_context():
    # Crear todas las tablas
    db.create_all()
    print("Tablas creadas correctamente")

    # Insertar usuarios de prueba solo si no existen
    from app import Usuario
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
    print("Usuarios de prueba creados")