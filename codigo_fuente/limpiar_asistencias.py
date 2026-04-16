from app import app, db
from sqlalchemy import text

with app.app_context():
    # Verificar que la tabla existe
    inspector = db.inspect(db.engine)
    if 'asistencias' not in inspector.get_table_names():
        print("La tabla 'asistencias' no existe. Creándola...")
        db.create_all()
    
    # SQL de limpieza (conserva la asistencia más reciente por alumno, curso y día)
    sql = text("""
        DELETE FROM asistencias 
        WHERE id NOT IN (
            SELECT MAX(a.id) 
            FROM asistencias a 
            JOIN sesiones s ON a.sesion_id = s.id 
            GROUP BY a.alumno_id, s.curso_id, DATE(a.timestamp)
        )
    """)
    
    resultado = db.session.execute(sql)
    db.session.commit()
    print(f"Eliminadas {resultado.rowcount} asistencias duplicadas.")