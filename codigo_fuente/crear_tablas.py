from app import app, db

with app.app_context():
    db.create_all()
    print("Tablas creadas correctamente")
    # Opcional: mostrar las tablas creadas
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    print("Tablas existentes:", inspector.get_table_names())