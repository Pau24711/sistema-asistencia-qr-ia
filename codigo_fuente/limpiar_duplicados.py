from app import app, db, Asistencia
from collections import defaultdict

with app.app_context():
    # Agrupar asistencias por (alumno_id, curso_id, fecha)
    grupos = defaultdict(list)
    for a in Asistencia.query.all():
        # Obtener el curso_id a través de la sesión
        if a.sesion_id:
            sesion = a.sesion  # esto es válido porque Asistencia tiene relación con Sesion
            # pero si falla, podemos obtener curso_id directamente:
            curso_id = sesion.curso_id if sesion else None
            if curso_id:
                fecha = a.timestamp.date()
                clave = (a.alumno_id, curso_id, fecha)
                grupos[clave].append(a)

    # Marcar duplicados (conservar la más reciente)
    to_delete = []
    for clave, lista in grupos.items():
        if len(lista) > 1:
            # Ordenar por timestamp descendente (más reciente primero)
            lista.sort(key=lambda x: x.timestamp, reverse=True)
            # Eliminar todos excepto el primero
            for a in lista[1:]:
                to_delete.append(a)

    # Eliminar
    for a in to_delete:
        db.session.delete(a)
    db.session.commit()
    print(f"Eliminadas {len(to_delete)} asistencias duplicadas.")