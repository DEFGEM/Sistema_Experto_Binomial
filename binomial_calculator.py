"""
============================================================================
SISTEMA EXPERTO DE CÁLCULO DE PROBABILIDAD BINOMIAL
============================================================================
Este módulo contiene el algoritmo para calcular la probabilidad de que
un alumno apruebe el cuatrimestre basándose en la distribución binomial.

Fórmula Binomial: P(X = k) = C(n,k) * p^k * q^(n-k)

Donde:
    n = número total de eventos (total de materias)
    k = número de eventos exitosos (materias aprobadas)
    p = probabilidad de éxito individual
    q = probabilidad de fracaso (1 - p)
============================================================================
"""

import math
from typing import Dict, List, Tuple, Any


def factorial(n: int) -> int:
    """
    ============================================
    FUNCIÓN: Calcular el factorial de un número
    ============================================
    
    El factorial se usa para calcular las combinaciones.
    n! = n × (n-1) × (n-2) × ... × 2 × 1
    
    Parámetro:
        n: Número entero positivo del cual calcular factorial
    
    Retorna:
        El factorial del número n
    """
    # Caso base: el factorial de 0 o 1 es 1
    if n <= 1:
        return 1
    
    # Usamos la función factorial de la librería math para eficiencia
    # Esta función calcula n! de forma optimizada
    return math.factorial(n)


def calcular_combinatoria(n: int, k: int) -> int:
    """
    ============================================
    FUNCIÓN: Calcular combinaciones C(n,k)
    ============================================
    
    Las combinaciones representan las formas de elegir k elementos
    de un conjunto de n elementos sin importar el orden.
    
    Fórmula: C(n,k) = n! / (k! × (n-k)!)
    
    Ejemplo: Si tienes 5 materias y quieres saber de cuántas formas
    puedes aprobar exactamente 3, usas C(5,3) = 10 formas
    
    Parámetros:
        n: Total de elementos (materias totales)
        k: Elementos a elegir (materias aprobadas)
    
    Retorna:
        Número de combinaciones posibles
    """
    # Validación: k no puede ser mayor que n ni negativo
    if k > n or k < 0:
        return 0
    
    # Calculamos C(n,k) usando la fórmula de combinaciones
    # Numerador: factorial de n (total de materias)
    numerador = factorial(n)
    
    # Denominador: factorial de k multiplicado por factorial de (n-k)
    denominador = factorial(k) * factorial(n - k)
    
    # División para obtener el número de combinaciones
    combinaciones = numerador // denominador
    
    return combinaciones


def calcular_probabilidad_exito_individual(calificaciones: List[float]) -> float:
    """
    ============================================
    FUNCIÓN: Calcular probabilidad de éxito individual (p)
    ============================================
    
    Esta función calcula la probabilidad 'p' basándose en el
    historial de calificaciones del alumno.
    
    La probabilidad se calcula como:
    p = (promedio_calificaciones / 10) × factor_aprobacion
    
    Donde factor_aprobacion considera cuántas veces ha aprobado.
    
    Parámetro:
        calificaciones: Lista de calificaciones históricas del alumno
    
    Retorna:
        Probabilidad de éxito (valor entre 0 y 1)
    """
    # Si no hay calificaciones, asumimos probabilidad neutral (50%)
    if not calificaciones:
        return 0.5
    
    # Calculamos el promedio de todas las calificaciones
    # Sumamos todas las calificaciones y dividimos entre el total
    suma_calificaciones = sum(calificaciones)
    total_calificaciones = len(calificaciones)
    promedio = suma_calificaciones / total_calificaciones
    
    # Calculamos cuántas calificaciones son aprobatorias (>= 7)
    # Esto nos da el historial de éxitos del alumno
    calificaciones_aprobatorias = [c for c in calificaciones if c >= 7]
    cantidad_aprobadas = len(calificaciones_aprobatorias)
    
    # Factor de aprobación: porcentaje de materias históricamente aprobadas
    # Ejemplo: si aprobó 8 de 10, factor = 0.8
    factor_aprobacion = cantidad_aprobadas / total_calificaciones
    
    # La probabilidad base es el promedio normalizado (0 a 1)
    # Dividimos entre 10 porque las calificaciones van de 0 a 10
    probabilidad_base = promedio / 10
    
    # Combinamos ambos factores para obtener la probabilidad final
    # Damos peso de 60% al promedio y 40% al historial de aprobación
    peso_promedio = 0.6
    peso_historial = 0.4
    
    probabilidad_final = (probabilidad_base * peso_promedio) + (factor_aprobacion * peso_historial)
    
    # Aseguramos que la probabilidad esté entre 0.01 y 0.99
    # para evitar casos extremos en el cálculo binomial
    probabilidad_final = max(0.01, min(0.99, probabilidad_final))
    
    return probabilidad_final


def calcular_probabilidad_binomial(n: int, k: int, p: float) -> float:
    """
    ============================================
    FUNCIÓN PRINCIPAL: Calcular probabilidad binomial
    ============================================
    
    Esta es la función central del sistema experto.
    Calcula la probabilidad de obtener exactamente k éxitos
    en n intentos, donde cada intento tiene probabilidad p de éxito.
    
    FÓRMULA BINOMIAL:
    P(X = k) = C(n,k) × p^k × q^(n-k)
    
    Donde:
        C(n,k) = Combinaciones de n en k
        p = Probabilidad de éxito individual
        q = Probabilidad de fracaso = 1 - p
        p^k = Probabilidad de k éxitos
        q^(n-k) = Probabilidad de (n-k) fracasos
    
    Parámetros:
        n: Número total de eventos (materias totales)
        k: Número de éxitos deseados (materias a aprobar)
        p: Probabilidad de éxito individual
    
    Retorna:
        Probabilidad de obtener exactamente k éxitos (0 a 1)
    """
    # Paso 1: Calcular q (probabilidad de fracaso)
    # q = 1 - p, porque la suma de éxito y fracaso debe ser 1
    q = 1 - p
    
    # Paso 2: Calcular las combinaciones C(n,k)
    # Esto nos dice de cuántas formas podemos elegir k materias de n
    combinaciones = calcular_combinatoria(n, k)
    
    # Paso 3: Calcular p^k (probabilidad de k éxitos)
    # Elevamos p a la potencia k para obtener la probabilidad
    # de que exactamente k materias sean aprobadas
    probabilidad_exitos = p ** k
    
    # Paso 4: Calcular q^(n-k) (probabilidad de n-k fracasos)
    # Elevamos q a la potencia (n-k) para obtener la probabilidad
    # de que exactamente (n-k) materias sean reprobadas
    cantidad_fracasos = n - k
    probabilidad_fracasos = q ** cantidad_fracasos
    
    # Paso 5: Multiplicar todos los componentes
    # La probabilidad binomial final es el producto de:
    # combinaciones × prob_éxitos × prob_fracasos
    probabilidad_binomial = combinaciones * probabilidad_exitos * probabilidad_fracasos
    
    return probabilidad_binomial


def calcular_probabilidad_aprobar_cuatrimestre(
    n: int, 
    k_actual: int, 
    p: float
) -> Dict[str, Any]:
    """
    ============================================
    FUNCIÓN: Calcular probabilidad de aprobar cuatrimestre
    ============================================
    
    Para aprobar el cuatrimestre según criterios UPQ:
    - Más del 50% de materias deben estar aprobadas
    - Cada materia requiere calificación mínima de 7
    
    Esta función calcula la probabilidad acumulada de aprobar
    al menos el mínimo de materias requeridas.
    
    Parámetros:
        n: Total de materias del cuatrimestre
        k_actual: Materias actualmente aprobadas
        p: Probabilidad de éxito individual
    
    Retorna:
        Diccionario con resultados detallados del análisis
    """
    # Paso 1: Calcular el mínimo de materias necesarias para aprobar
    # Más del 50% significa: floor(n/2) + 1 materias
    minimo_requerido = (n // 2) + 1
    
    # Paso 2: Calcular probabilidad de aprobar exactamente k materias
    # para cada valor de k desde el mínimo hasta n
    probabilidades_individuales = {}
    
    for k in range(n + 1):
        # Calculamos P(X = k) para cada posible número de materias aprobadas
        prob = calcular_probabilidad_binomial(n, k, p)
        probabilidades_individuales[k] = prob
    
    # Paso 3: Calcular probabilidad ACUMULADA de aprobar el cuatrimestre
    # P(X >= mínimo) = P(X = mínimo) + P(X = mínimo+1) + ... + P(X = n)
    # Esta es la suma de probabilidades de aprobar el cuatrimestre
    probabilidad_aprobar = 0
    
    for k in range(minimo_requerido, n + 1):
        # Sumamos las probabilidades de aprobar k o más materias
        probabilidad_aprobar += probabilidades_individuales[k]
    
    # Paso 4: Calcular probabilidad de REPROBAR el cuatrimestre
    # P(reprobar) = 1 - P(aprobar)
    probabilidad_reprobar = 1 - probabilidad_aprobar
    
    # Paso 5: Determinar el estado actual del alumno
    porcentaje_aprobadas = (k_actual / n * 100) if n > 0 else 0
    estado_actual = "Aprobando" if k_actual >= minimo_requerido else "En riesgo"
    
    # Paso 6: Calcular materias pendientes por aprobar
    materias_faltantes = max(0, minimo_requerido - k_actual)
    
    # Paso 7: Determinar el nivel de riesgo basado en la probabilidad
    # Clasificamos en categorías con colores asociados
    if probabilidad_aprobar >= 0.8:
        nivel_riesgo = "BAJO"
        color = "verde"
        mensaje = "Excelente probabilidad de aprobar el cuatrimestre"
    elif probabilidad_aprobar >= 0.6:
        nivel_riesgo = "MODERADO"
        color = "amarillo"
        mensaje = "Buena probabilidad, pero se recomienda esfuerzo adicional"
    elif probabilidad_aprobar >= 0.4:
        nivel_riesgo = "ALTO"
        color = "naranja"
        mensaje = "Probabilidad regular, se requiere atención inmediata"
    else:
        nivel_riesgo = "CRÍTICO"
        color = "rojo"
        mensaje = "Alta probabilidad de reprobar, situación crítica"
    
    # Paso 8: Construir el diccionario de resultados
    resultados = {
        # Datos de entrada
        "total_materias": n,
        "materias_aprobadas": k_actual,
        "materias_reprobadas": n - k_actual,
        "probabilidad_exito_individual": round(p, 4),
        
        # Requisitos
        "minimo_requerido": minimo_requerido,
        "materias_faltantes": materias_faltantes,
        
        # Probabilidades calculadas
        "probabilidad_aprobar": round(probabilidad_aprobar, 4),
        "probabilidad_reprobar": round(probabilidad_reprobar, 4),
        "porcentaje_aprobar": round(probabilidad_aprobar * 100, 2),
        "porcentaje_reprobar": round(probabilidad_reprobar * 100, 2),
        
        # Estado y riesgo
        "estado_actual": estado_actual,
        "porcentaje_aprobadas": round(porcentaje_aprobadas, 2),
        "nivel_riesgo": nivel_riesgo,
        "color": color,
        "mensaje": mensaje,
        
        # Desglose de probabilidades individuales
        "probabilidades_desglose": {
            k: round(prob * 100, 2) 
            for k, prob in probabilidades_individuales.items()
        }
    }
    
    return resultados


def analizar_alumno_completo(
    materias_info: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    ============================================
    FUNCIÓN: Análisis completo del alumno
    ============================================
    
    Realiza un análisis integral de todas las materias
    del alumno para generar la predicción final.
    
    Parámetro:
        materias_info: Lista de diccionarios con información de materias
                      Cada diccionario contiene:
                      - nombre: Nombre de la materia
                      - calificaciones: Lista de calificaciones parciales
                      - promedio: Promedio de la materia
    
    Retorna:
        Análisis completo con predicción binomial
    """
    # Paso 1: Contar el total de materias
    n = len(materias_info)
    
    # Si no hay materias, retornamos valores por defecto
    if n == 0:
        return {
            "error": "No hay materias registradas",
            "total_materias": 0,
            "probabilidad_aprobar": 0,
            "nivel_riesgo": "SIN DATOS",
            "color": "gris"
        }
    
    # Paso 2: Clasificar materias en aprobadas y reprobadas
    materias_aprobadas = []
    materias_reprobadas = []
    todas_calificaciones = []
    
    for materia in materias_info:
        promedio = materia.get("promedio", 0)
        nombre = materia.get("nombre", "Sin nombre")
        
        # Recolectamos todas las calificaciones para calcular p
        calificaciones = materia.get("calificaciones", [])
        todas_calificaciones.extend(calificaciones)
        
        # Clasificamos según el criterio UPQ (>= 7 es aprobado)
        if promedio >= 7:
            materias_aprobadas.append({
                "nombre": nombre,
                "promedio": promedio,
                "estado": "APROBADA"
            })
        else:
            materias_reprobadas.append({
                "nombre": nombre,
                "promedio": promedio,
                "estado": "REPROBADA"
            })
    
    # Paso 3: Contar materias aprobadas (k)
    k = len(materias_aprobadas)
    
    # Paso 4: Calcular probabilidad de éxito individual (p)
    # Basada en el historial de calificaciones
    p = calcular_probabilidad_exito_individual(todas_calificaciones)
    
    # Paso 5: Calcular la probabilidad binomial de aprobar
    resultados_binomial = calcular_probabilidad_aprobar_cuatrimestre(n, k, p)
    
    # Paso 6: Agregar información detallada de materias
    resultados_binomial["materias_aprobadas_lista"] = materias_aprobadas
    resultados_binomial["materias_reprobadas_lista"] = materias_reprobadas
    
    # Paso 7: Calcular promedio general del alumno
    if todas_calificaciones:
        promedio_general = sum(todas_calificaciones) / len(todas_calificaciones)
    else:
        promedio_general = 0
    
    resultados_binomial["promedio_general"] = round(promedio_general, 2)
    
    # Paso 8: Generar recomendaciones basadas en el análisis
    recomendaciones = generar_recomendaciones(resultados_binomial)
    resultados_binomial["recomendaciones"] = recomendaciones
    
    return resultados_binomial


def generar_recomendaciones(analisis: Dict[str, Any]) -> List[str]:
    """
    ============================================
    FUNCIÓN: Generar recomendaciones personalizadas
    ============================================
    
    Basándose en el análisis binomial, genera recomendaciones
    específicas para mejorar el rendimiento del alumno.
    
    Parámetro:
        analisis: Diccionario con resultados del análisis binomial
    
    Retorna:
        Lista de recomendaciones textuales
    """
    recomendaciones = []
    
    probabilidad = analisis.get("probabilidad_aprobar", 0)
    materias_faltantes = analisis.get("materias_faltantes", 0)
    nivel_riesgo = analisis.get("nivel_riesgo", "")
    
    # Recomendaciones según nivel de riesgo
    if nivel_riesgo == "CRÍTICO":
        recomendaciones.append("⚠️ Buscar asesoría académica inmediata")
        recomendaciones.append("📚 Priorizar el estudio de materias reprobadas")
        recomendaciones.append("👨‍🏫 Solicitar tutorías personalizadas")
    elif nivel_riesgo == "ALTO":
        recomendaciones.append("📖 Aumentar las horas de estudio diarias")
        recomendaciones.append("📝 Formar grupos de estudio")
        recomendaciones.append("🎯 Enfocarse en las materias más difíciles")
    elif nivel_riesgo == "MODERADO":
        recomendaciones.append("✅ Mantener el ritmo de estudio actual")
        recomendaciones.append("📊 Revisar áreas de oportunidad")
        recomendaciones.append("🔄 Continuar con prácticas constantes")
    else:
        recomendaciones.append("🌟 Excelente desempeño, continuar así")
        recomendaciones.append("💪 Ayudar a compañeros con dificultades")
        recomendaciones.append("🎓 Prepararse para el siguiente nivel")
    
    # Recomendación sobre materias faltantes
    if materias_faltantes > 0:
        recomendaciones.append(
            f"📌 Necesitas aprobar {materias_faltantes} materia(s) más para asegurar el cuatrimestre"
        )
    
    return recomendaciones


# ============================================
# FUNCIÓN DE PRUEBA Y DEMOSTRACIÓN
# ============================================
if __name__ == "__main__":
    # Ejemplo de uso del sistema experto
    print("=" * 60)
    print("DEMOSTRACIÓN DEL SISTEMA EXPERTO BINOMIAL")
    print("=" * 60)
    
    # Datos de ejemplo de un alumno
    materias_ejemplo = [
        {"nombre": "Matemáticas", "calificaciones": [8, 7, 9], "promedio": 8},
        {"nombre": "Física", "calificaciones": [6, 7, 5], "promedio": 6},
        {"nombre": "Programación", "calificaciones": [9, 10, 8], "promedio": 9},
        {"nombre": "Base de Datos", "calificaciones": [7, 8, 7], "promedio": 7.3},
        {"nombre": "Inglés", "calificaciones": [5, 6, 5], "promedio": 5.3},
    ]
    
    # Ejecutar análisis
    resultado = analizar_alumno_completo(materias_ejemplo)
    
    # Mostrar resultados
    print(f"\nTotal de materias: {resultado['total_materias']}")
    print(f"Materias aprobadas: {resultado['materias_aprobadas']}")
    print(f"Materias reprobadas: {resultado['materias_reprobadas']}")
    print(f"\nProbabilidad de éxito individual (p): {resultado['probabilidad_exito_individual']}")
    print(f"Probabilidad de aprobar cuatrimestre: {resultado['porcentaje_aprobar']}%")
    print(f"Nivel de riesgo: {resultado['nivel_riesgo']}")
    print(f"Estado: {resultado['mensaje']}")
