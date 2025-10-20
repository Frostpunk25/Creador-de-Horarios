# utils.py
"""
Funciones auxiliares para el sistema de horarios académicos.
"""

from typing import Tuple, Dict
from collections import defaultdict, Counter
from data import Instance

def pretty_assignment(assign_map: Dict[str, Tuple[int, str]]) -> str:
    """Muestra las asignaciones de forma legible"""
    if not assign_map:
        return "No hay asignaciones"
    
    lines = ["ASIGNACIONES:", "-" * 40]
    
    # Ordenar por timeslot
    sorted_assignments = sorted(assign_map.items(), key=lambda x: x[1][0])
    
    for event_id, (timeslot, room_id) in sorted_assignments:
        lines.append(f"{event_id} -> Timeslot {timeslot}, Sala {room_id}")
    
    return "\n".join(lines)

def validate_solution(instance: Instance, assignment: Dict[str, Tuple[int, str]]) -> int:
    """Cuenta cuántas restricciones se violan en la solución"""
    if not assignment:
        return 999  # Muchos conflictos si no hay asignación
    
    conflicts = 0
    teacher_schedule = defaultdict(list)  # (profesor, timeslot) -> [eventos]
    room_schedule = defaultdict(list)     # (sala, timeslot) -> [eventos]
    
    for event_id, (timeslot, room_id) in assignment.items():
        # Buscar el evento
        event = None
        for e in instance.events:
            if e.id == event_id:
                event = e
                break
        
        if event is None:
            conflicts += 1
            continue
        
        # Buscar la sala
        room = None
        for r in instance.rooms:
            if r.id == room_id:
                room = r
                break
        
        if room is None:
            conflicts += 1
            continue
        
        # Verificar restricciones básicas
        if timeslot in event.unavailable_slots:
            conflicts += 1
        if timeslot in room.unavailable_slots:
            conflicts += 1
        if room.room_type != event.room_type:
            conflicts += 1
        if room.capacity < event.students:
            conflicts += 1
        
        # Registrar para verificar conflictos de horario
        teacher_schedule[(event.teacher, timeslot)].append(event_id)
        room_schedule[(room_id, timeslot)].append(event_id)
    
    # Contar conflictos de horario (múltiples eventos al mismo tiempo)
    for events in teacher_schedule.values():
        if len(events) > 1:
            conflicts += len(events) - 1
    
    for events in room_schedule.values():
        if len(events) > 1:
            conflicts += len(events) - 1
    
    return conflicts

def print_solution_stats(instance: Instance, assignment: Dict[str, Tuple[int, str]]) -> None:
    """Muestra estadísticas básicas de la solución"""
    if not assignment:
        print("No hay asignaciones para analizar")
        return
    
    print(f"\nESTADÍSTICAS:")
    print("-" * 30)
    
    # Estadísticas básicas
    total_events = len(instance.events)
    assigned_events = len(assignment)
    coverage = (assigned_events/total_events)*100
    
    print(f"Eventos: {assigned_events}/{total_events} ({coverage:.1f}%)")
    
    # Contar uso de salas y profesores
    room_usage = Counter()
    teacher_usage = Counter()
    
    for event_id, (timeslot, room_id) in assignment.items():
        room_usage[room_id] += 1
        
        # Buscar el profesor
        for event in instance.events:
            if event.id == event_id:
                teacher_usage[event.teacher] += 1
                break
    
    # Mostrar salas más usadas
    if room_usage:
        most_used = room_usage.most_common(3)
        print(f"Salas más usadas: {', '.join([f'{room}({count})' for room, count in most_used])}")
    
    # Mostrar profesores más ocupados
    if teacher_usage:
        most_busy = teacher_usage.most_common(3)
        print(f"Profesores más ocupados: {', '.join([f'{teacher}({count})' for teacher, count in most_busy])}")

# Funciones adicionales simplificadas

def export_to_csv(assignment: Dict[str, Tuple[int, str]], filename: str) -> None:
    """Exporta la solución a un archivo CSV"""
    import csv
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Evento', 'Timeslot', 'Sala'])
        
        for event_id, (timeslot, room_id) in assignment.items():
            writer.writerow([event_id, timeslot, room_id])
    
    print(f"Solución guardada en: {filename}")