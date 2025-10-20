# 🎓 Sistema de Resolución de Horarios Académicos

Un sistema simple y eficiente para resolver el problema de asignación de horarios académicos usando algoritmos de búsqueda como **A*** y **Búsqueda Tabú**.

## 🎯 ¿Qué hace este sistema?

Resuelve el problema de asignar clases a salas y horarios respetando estas restricciones:

- ✅ **Un profesor no puede dar dos clases al mismo tiempo**
- ✅ **Una sala no puede tener dos clases simultáneamente**  
- ✅ **La capacidad de la sala debe ser ≥ número de estudiantes**
- ✅ **Compatibilidad de tipo de sala** (laboratorio vs aula teórica)
- ✅ **Disponibilidad específica** de profesores y salas

## 🚀 Uso Rápido

### Requisitos
- Python 3.7+
- No se requieren librerías externas

### Comandos básicos

```bash
# Resolver con A* (por defecto)
python3 main.py

# Resolver con Búsqueda Tabú (más rápido)
python3 main.py --solver tabu

# Usar archivo específico
python3 main.py -i mi_instancia.json

# Ver asignación detallada
python3 main.py --verbose

# Generar nueva instancia
python3 gen_instances.py
```

## 🔍 Algoritmos

### A* (A-Star)
- **Ventaja**: Garantiza solución óptima
- **Desventaja**: Lento para instancias grandes
- **Uso**: `python3 main.py --solver astar`

### Búsqueda Tabú ⭐ (Recomendado)
- **Ventaja**: Muy rápido, funciona con instancias grandes
- **Desventaja**: No garantiza solución óptima (pero encuentra soluciones factibles)
- **Uso**: `python3 main.py --solver tabu`

## 📁 Estructura del Proyecto

```
CreadorHorarios/
├── main.py                 # Programa principal
├── astar.py               # Algoritmo A*
├── tabu.py                # Algoritmo Búsqueda Tabú
├── data.py                # Estructuras de datos
├── utils.py               # Funciones auxiliares
├── gen_instances.py       # Generador de instancias
├── generated_instance.json # Instancia de ejemplo
└── README.md              # Esta documentación
```

## 📊 Formato de Datos (JSON)

```json
{
  "timeslots": 10,
  "rooms": [
    {
      "id": "R001",
      "capacity": 40,
      "room_type": "theory",
      "unavailable_slots": [2, 5]
    }
  ],
  "events": [
    {
      "id": "COURSE0001_1",
      "course_id": "COURSE0001", 
      "teacher": "T001",
      "students": 25,
      "room_type": "theory",
      "unavailable_slots": [1, 3]
    }
  ]
}
```

## 💡 Ejemplos de Uso

### Ejemplo 1: Resolución básica
```bash
# Generar instancia
python3 gen_instances.py

# Resolver con Búsqueda Tabú
python3 main.py --solver tabu
```

### Ejemplo 2: Instancia personalizada
```bash
# Generar instancia grande
python3 gen_instances.py --out grande.json --timeslots 20 --num_rooms 15 --num_events 100

# Resolver
python3 main.py -i grande.json --solver tabu
```

### Ejemplo 3: Comparar algoritmos
```bash
# A*
python3 main.py --solver astar > resultados_astar.txt

# Búsqueda Tabú  
python3 main.py --solver tabu > resultados_tabu.txt
```

## ⚙️ Parámetros Avanzados

### Búsqueda Tabú
```bash
python3 main.py --solver tabu --max-iter 2000 --tabu-tenure 15
```

### A*
```bash
python3 main.py --solver astar --time-limit 30
```

### Generador de instancias
```bash
python3 gen_instances.py --timeslots 15 --num_rooms 10 --num_events 50 --num_teachers 20
```

## 📈 Interpretación de Resultados

### Salida típica:
```
Cargando: generated_instance.json
Instancia cargada: 15 eventos, 10 salas

Usando algoritmo: tabu
Iniciando resolución...

==================================================
RESULTADOS
==================================================
¡Solución encontrada!
Tiempo: 0.0001 segundos
Solución válida: 0 conflictos

ESTADÍSTICAS:
------------------------------
Eventos: 15/15 (100.0%)
Salas más usadas: R008(3), R010(3), R001(3)
Profesores más ocupados: T002(4), T005(3), T004(2)
```

### Significado:
- **Solución válida: 0 conflictos** = Todas las restricciones se cumplen
- **Eventos: 15/15 (100.0%)** = Todos los eventos fueron asignados
- **Salas más usadas** = Distribución del uso de salas
- **Profesores más ocupados** = Carga de trabajo por profesor

## 🔧 Solución de Problemas

### "No se encontró solución factible"
**Causas posibles:**
- Instancia demasiado restrictiva
- Pocas salas para el número de eventos
- Muchos slots no disponibles

**Soluciones:**
```bash
# Generar instancia menos restrictiva
python3 gen_instances.py --ensure_feasible true --max_unavail_room 1

# Aumentar recursos
python3 gen_instances.py --num_rooms 20 --timeslots 20

# Usar Búsqueda Tabú (puede encontrar soluciones que A* no encuentra)
python3 main.py --solver tabu --max-iter 5000
```

### A* es muy lento
```bash
# Establecer límite de tiempo
python3 main.py --solver astar --time-limit 30

# Usar Búsqueda Tabú para instancias grandes
python3 main.py --solver tabu
```

## 🎯 Recomendaciones

### Para instancias pequeñas (< 50 eventos)
- Usar **A*** para garantizar solución óptima
- Configurar límite de tiempo razonable

### Para instancias medianas (50-200 eventos)  
- Probar **A*** primero con límite de tiempo
- Si es lento, usar **Búsqueda Tabú**

### Para instancias grandes (> 200 eventos)
- Usar **Búsqueda Tabú** directamente
- Ajustar parámetros según resultados

## 📚 Conceptos Técnicos

- **Restricciones Hard**: Restricciones que deben cumplirse obligatoriamente
- **Factibilidad**: Existencia de al menos una solución válida
- **A***: Algoritmo de búsqueda informada que garantiza solución óptima
- **Búsqueda Tabú**: Metaheurístico que usa memoria para evitar ciclos
- **MRV**: Heurística que prioriza variables con menos opciones

## 🤝 Contribuciones

Este proyecto está diseñado para ser extensible. Mejoras posibles:

1. **Nuevos algoritmos**: Simulated Annealing, Genetic Algorithms
2. **Restricciones soft**: Preferencias de horarios, proximidad de salas
3. **Interfaz gráfica**: Visualización de horarios
4. **Optimizaciones**: Paralelización, estructuras de datos más eficientes

## 📄 Licencia

Proyecto de uso educativo y académico. Úsalo libremente para aprender sobre algoritmos de búsqueda y problemas de timetabling.

---

**¿Necesitas ayuda?** Revisa la sección de solución de problemas o ejecuta `python3 main.py --help` para ver todas las opciones disponibles.