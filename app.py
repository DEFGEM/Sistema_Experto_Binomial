"""
============================================================================
SISTEMA EXPERTO UPQ - Aplicación Principal Flask
============================================================================
Sistema para cálculo de probabilidades de aprobar el cuatrimestre
basado en distribución binomial.
============================================================================
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from functools import wraps
from database import db
from binomial_calculator import analizar_alumno_completo, calcular_probabilidad_aprobar_cuatrimestre, calcular_probabilidad_exito_individual

app = Flask(__name__)
app.secret_key = 'sistema_experto_upq_2024_secreto'

# ============================================
# DECORADORES
# ============================================

def login_required(f):
    """Decorador para requerir autenticación"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged' not in session:
            flash('Debes iniciar sesión para acceder', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# ============================================
# RUTAS DE AUTENTICACIÓN
# ============================================

@app.route('/')
def index():
    """Página principal - redirige al login o dashboard"""
    if 'admin_logged' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de inicio de sesión"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if db.verificar_admin(username, password):
            session['admin_logged'] = True
            session['admin_user'] = username
            flash('Bienvenido al Sistema Experto UPQ', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Credenciales incorrectas', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """Cerrar sesión"""
    session.clear()
    flash('Sesión cerrada correctamente', 'info')
    return redirect(url_for('login'))


# ============================================
# RUTAS DEL DASHBOARD
# ============================================

@app.route('/dashboard')
@login_required
def dashboard():
    """Panel principal con estadísticas generales"""
    alumnos = db.obtener_todos_alumnos()
    
    # Calcular estadísticas generales
    total_alumnos = len(alumnos)
    alumnos_riesgo_alto = 0
    alumnos_riesgo_bajo = 0
    
    estadisticas_alumnos = []
    
    for alumno in alumnos:
        if alumno.get('materias'):
            materias_info = []
            for materia in alumno['materias'].values():
                califs = [c for c in materia['calificaciones'].values() if c is not None]
                materias_info.append({
                    'nombre': materia['nombre'],
                    'calificaciones': califs,
                    'promedio': materia['promedio']
                })
            
            if materias_info:
                analisis = analizar_alumno_completo(materias_info)
                estadisticas_alumnos.append({
                    'alumno': alumno,
                    'analisis': analisis
                })
                
                if analisis['nivel_riesgo'] in ['CRÍTICO', 'ALTO']:
                    alumnos_riesgo_alto += 1
                else:
                    alumnos_riesgo_bajo += 1
    
    return render_template('dashboard.html', 
                         total_alumnos=total_alumnos,
                         alumnos_riesgo_alto=alumnos_riesgo_alto,
                         alumnos_riesgo_bajo=alumnos_riesgo_bajo,
                         estadisticas_alumnos=estadisticas_alumnos)


# ============================================
# RUTAS CRUD ALUMNOS
# ============================================

@app.route('/alumnos')
@login_required
def listar_alumnos():
    """Lista todos los alumnos"""
    alumnos = db.obtener_todos_alumnos()
    return render_template('alumnos/lista.html', alumnos=alumnos)


@app.route('/alumnos/crear', methods=['GET', 'POST'])
@login_required
def crear_alumno():
    """Crear nuevo alumno"""
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        matricula = request.form.get('matricula')
        carrera = request.form.get('carrera')
        cuatrimestre = int(request.form.get('cuatrimestre', 1))
        
        if nombre and matricula and carrera:
            alumno = db.crear_alumno(nombre, matricula, carrera, cuatrimestre)
            flash(f'Alumno {nombre} registrado exitosamente', 'success')
            return redirect(url_for('ver_alumno', id_alumno=alumno['id']))
        else:
            flash('Todos los campos son requeridos', 'danger')
    
    return render_template('alumnos/crear.html')


@app.route('/alumnos/<id_alumno>')
@login_required
def ver_alumno(id_alumno):
    """Ver detalle de un alumno con análisis de probabilidad"""
    alumno = db.obtener_alumno(id_alumno)
    
    if not alumno:
        flash('Alumno no encontrado', 'danger')
        return redirect(url_for('listar_alumnos'))
    
    # Preparar datos para el análisis binomial
    analisis = None
    if alumno.get('materias'):
        materias_info = []
        for materia in alumno['materias'].values():
            califs = [c for c in materia['calificaciones'].values() if c is not None]
            materias_info.append({
                'nombre': materia['nombre'],
                'calificaciones': califs,
                'promedio': materia['promedio']
            })
        
        if materias_info:
            analisis = analizar_alumno_completo(materias_info)
    
    return render_template('alumnos/detalle.html', alumno=alumno, analisis=analisis)


@app.route('/alumnos/<id_alumno>/editar', methods=['GET', 'POST'])
@login_required
def editar_alumno(id_alumno):
    """Editar datos de un alumno"""
    alumno = db.obtener_alumno(id_alumno)
    
    if not alumno:
        flash('Alumno no encontrado', 'danger')
        return redirect(url_for('listar_alumnos'))
    
    if request.method == 'POST':
        datos = {
            'nombre': request.form.get('nombre'),
            'matricula': request.form.get('matricula'),
            'carrera': request.form.get('carrera'),
            'cuatrimestre': int(request.form.get('cuatrimestre', 1))
        }
        
        db.actualizar_alumno(id_alumno, datos)
        flash('Alumno actualizado correctamente', 'success')
        return redirect(url_for('ver_alumno', id_alumno=id_alumno))
    
    return render_template('alumnos/editar.html', alumno=alumno)


@app.route('/alumnos/<id_alumno>/eliminar', methods=['POST'])
@login_required
def eliminar_alumno(id_alumno):
    """Eliminar un alumno"""
    if db.eliminar_alumno(id_alumno):
        flash('Alumno eliminado correctamente', 'success')
    else:
        flash('Error al eliminar alumno', 'danger')
    
    return redirect(url_for('listar_alumnos'))


# ============================================
# RUTAS CRUD MATERIAS
# ============================================

@app.route('/alumnos/<id_alumno>/materias/agregar', methods=['POST'])
@login_required
def agregar_materia(id_alumno):
    """Agregar materia a un alumno"""
    nombre_materia = request.form.get('nombre_materia')
    
    if nombre_materia:
        materia = db.agregar_materia(id_alumno, nombre_materia)
        if materia:
            flash(f'Materia "{nombre_materia}" agregada correctamente', 'success')
        else:
            flash('Error al agregar materia', 'danger')
    else:
        flash('El nombre de la materia es requerido', 'warning')
    
    return redirect(url_for('ver_alumno', id_alumno=id_alumno))


@app.route('/alumnos/<id_alumno>/materias/<id_materia>/calificacion', methods=['POST'])
@login_required
def actualizar_calificacion(id_alumno, id_materia):
    """Actualizar calificación de un parcial"""
    parcial = request.form.get('parcial')
    calificacion = float(request.form.get('calificacion', 0))
    
    # Validar calificación (0-10)
    if 0 <= calificacion <= 10:
        materia = db.actualizar_calificaciones(id_alumno, id_materia, parcial, calificacion)
        if materia:
            # Determinar si la materia cambió de estado
            estado = materia['estado']
            if estado == 'APROBADA':
                flash(f'Calificación guardada. ¡Materia APROBADA con {materia["promedio"]}!', 'success')
            elif estado == 'REPROBADA':
                flash(f'Calificación guardada. Materia en riesgo con promedio {materia["promedio"]}', 'warning')
            else:
                flash('Calificación guardada correctamente', 'info')
        else:
            flash('Error al guardar calificación', 'danger')
    else:
        flash('La calificación debe estar entre 0 y 10', 'danger')
    
    return redirect(url_for('ver_alumno', id_alumno=id_alumno))


@app.route('/alumnos/<id_alumno>/materias/<id_materia>/eliminar', methods=['POST'])
@login_required
def eliminar_materia(id_alumno, id_materia):
    """Eliminar una materia"""
    if db.eliminar_materia(id_alumno, id_materia):
        flash('Materia eliminada correctamente', 'success')
    else:
        flash('Error al eliminar materia', 'danger')
    
    return redirect(url_for('ver_alumno', id_alumno=id_alumno))


# ============================================
# API PARA CÁLCULOS EN TIEMPO REAL
# ============================================

@app.route('/api/calcular-probabilidad/<id_alumno>')
@login_required
def api_calcular_probabilidad(id_alumno):
    """API para calcular probabilidad en tiempo real"""
    alumno = db.obtener_alumno(id_alumno)
    
    if not alumno or not alumno.get('materias'):
        return jsonify({'error': 'No hay datos suficientes'})
    
    materias_info = []
    for materia in alumno['materias'].values():
        califs = [c for c in materia['calificaciones'].values() if c is not None]
        materias_info.append({
            'nombre': materia['nombre'],
            'calificaciones': califs,
            'promedio': materia['promedio']
        })
    
    analisis = analizar_alumno_completo(materias_info)
    return jsonify(analisis)


@app.route('/reportes/probabilidad')
@login_required
def reporte_probabilidad():
    """Reporte de probabilidades de todos los alumnos"""
    alumnos = db.obtener_todos_alumnos()
    reportes = []
    
    for alumno in alumnos:
        if alumno.get('materias'):
            materias_info = []
            for materia in alumno['materias'].values():
                califs = [c for c in materia['calificaciones'].values() if c is not None]
                materias_info.append({
                    'nombre': materia['nombre'],
                    'calificaciones': califs,
                    'promedio': materia['promedio']
                })
            
            if materias_info:
                analisis = analizar_alumno_completo(materias_info)
                reportes.append({
                    'alumno': alumno,
                    'analisis': analisis
                })
    
    # Ordenar por nivel de riesgo (crítico primero)
    orden_riesgo = {'CRÍTICO': 0, 'ALTO': 1, 'MODERADO': 2, 'BAJO': 3}
    reportes.sort(key=lambda x: orden_riesgo.get(x['analisis']['nivel_riesgo'], 4))
    
    return render_template('reportes/probabilidad.html', reportes=reportes)


# ============================================
# MANEJO DE ERRORES
# ============================================

@app.errorhandler(404)
def not_found(e):
    flash('Página no encontrada', 'warning')
    return redirect(url_for('dashboard'))


@app.errorhandler(500)
def server_error(e):
    flash('Error interno del servidor', 'danger')
    return redirect(url_for('dashboard'))


# ============================================
# INICIAR APLICACIÓN
# ============================================

if __name__ == '__main__':
    print("=" * 60)
    print("SISTEMA EXPERTO UPQ - Probabilidad Binomial")
    print("=" * 60)
    print("Credenciales por defecto: admin / admin123")
    print("Accede a: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
