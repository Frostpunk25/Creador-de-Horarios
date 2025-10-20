#!/usr/bin/env python3
"""
gen_instances.py

Generador de instancias JSON para el timetabling (hard-constraints).
- Función principal: generate_instance(path, **kwargs)
- CLI para generar desde terminal.

Salida: fichero JSON con keys: timeslots, rooms, events
"""
from pathlib import Path
import json
import random
from typing import Tuple, Dict, Any, List

def generate_instance(path: str,
                      timeslots: int = 10,
                      num_rooms: int = 10,
                      num_events: int = 10,
                      num_teachers: int = 5,
                      lab_ratio: float = 0.25,
                      min_capacity: int = 15,
                      max_capacity: int = 60,
                      min_students: int = 10,
                      max_students: int = 50,
                      max_unavail_room: int = 2,
                      max_unavail_event: int = 3,
                      seed: int = 1,
                      ensure_feasible: bool = True
                      ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Genera y guarda un JSON de instancia.
    Devuelve (instance_dict, stats).
    """
    if seed is not None:
        random.seed(seed)

    # ---- Crear salas ----
    rooms: List[Dict[str, Any]] = []
    for i in range(num_rooms):
        room_type = "lab" if random.random() < lab_ratio else "theory"
        capacity = random.randint(min_capacity, max_capacity)
        unav_count = random.randint(0, max_unavail_room)
        unavailable_slots = sorted(random.sample(range(timeslots), min(unav_count, timeslots)))
        rooms.append({
            "id": f"R{i+1:03d}",
            "capacity": capacity,
            "room_type": room_type,
            "unavailable_slots": unavailable_slots
        })

    # asegurar que existen ambos tipos
    types_present = set(r["room_type"] for r in rooms)
    if "lab" not in types_present:
        rooms[random.randrange(len(rooms))]["room_type"] = "lab"
    if "theory" not in types_present:
        rooms[random.randrange(len(rooms))]["room_type"] = "theory"

    # agrupar salas por tipo
    rooms_by_type = {}
    for r in rooms:
        rooms_by_type.setdefault(r["room_type"], []).append(r)

    # ---- Profesores y disponibilidad ----
    teachers = [f"T{i+1:03d}" for i in range(max(1, num_teachers))]
    teacher_unavail = {}
    # número de slots no disponibles por profesor (aleatorio pero razonable)
    for t in teachers:
        unav_count = random.randint(0, max(0, max_unavail_event // 2))
        teacher_unavail[t] = sorted(random.sample(range(timeslots), min(unav_count, timeslots-1)))

    # ---- Crear eventos (garantizando factibilidad en la medida de lo posible) ----
    events: List[Dict[str, Any]] = []
    max_room_capacity = max(r["capacity"] for r in rooms)

    for e_i in range(num_events):
        course_id = f"COURSE{(e_i//3)+1:04d}"
        ev_id = f"{course_id}_{(e_i%3)+1}"
        teacher = random.choice(teachers)

        # tamaño de clase (capado a la máxima capacidad de sala)
        students = random.randint(min_students, max_students)
        if students > max_room_capacity:
            students = max_room_capacity

        # elegir tipo sala preferente (probabilidad según lab_ratio)
        room_type = "lab" if random.random() < lab_ratio else "theory"
        # si no hay sala suficiente para 'students' en ese tipo, intentar el otro
        if not any(r["capacity"] >= students for r in rooms_by_type.get(room_type, [])):
            other = "lab" if room_type == "theory" else "theory"
            if any(r["capacity"] >= students for r in rooms_by_type.get(other, [])):
                room_type = other
            else:
                # reducir students a la máxima que exista
                students = min(students, max(r["capacity"] for r in rooms))

        ev_unav_count = random.randint(0, max_unavail_event)
        ev_unav = set(random.sample(range(timeslots), min(ev_unav_count, timeslots-1)))

        # comprobar existencia de timeslot/room factible
        feasible_ts = []
        for ts in range(timeslots):
            if ts in teacher_unavail[teacher]: continue
            if ts in ev_unav: continue
            ok_room = False
            for r in rooms_by_type.get(room_type, []):
                if ts in r["unavailable_slots"]: continue
                if r["capacity"] >= students:
                    ok_room = True
                    break
            if ok_room:
                feasible_ts.append(ts)

        # Relajaciones para evitar instancias trivially infeasible
        relax_attempts = 0
        while ensure_feasible and not feasible_ts and relax_attempts < 5:
            if ev_unav:
                ev_unav = set(list(ev_unav)[:max(0, len(ev_unav)//2)])
            else:
                # intentar cambiar tipo de sala
                room_type = "lab" if room_type == "theory" else "theory"
            feasible_ts = []
            for ts in range(timeslots):
                if ts in teacher_unavail[teacher]: continue
                if ts in ev_unav: continue
                for r in rooms_by_type.get(room_type, []):
                    if ts in r["unavailable_slots"]: continue
                    if r["capacity"] >= students:
                        feasible_ts.append(ts)
                        break
            relax_attempts += 1

        # última medida: reducir students y eliminar ev_unav
        if ensure_feasible and not feasible_ts:
            best_room = max(rooms, key=lambda rr: rr["capacity"])
            students = min(students, best_room["capacity"])
            ev_unav = set()
            feasible_ts = []
            for ts in range(timeslots):
                if ts in teacher_unavail[teacher]: continue
                for r in rooms_by_type.get(best_room["room_type"], []):
                    if ts in r["unavailable_slots"]: continue
                    if r["capacity"] >= students:
                        feasible_ts.append(ts)
                        break

        # si aún no hay feasible_ts y ensure_feasible=False, dejamos tal cual (posible infactibilidad)
        events.append({
            "id": ev_id,
            "course_id": course_id,
            "teacher": teacher,
            "students": students,
            "room_type": room_type,
            "unavailable_slots": sorted(list(ev_unav))
        })

    instance = {
        "timeslots": timeslots,
        "rooms": rooms,
        "events": events
    }

    # guardar fichero
    path_obj = Path(path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)
    with open(path_obj, "w", encoding="utf-8") as f:
        json.dump(instance, f, indent=2, ensure_ascii=False)

    stats = {
        "path": str(path_obj),
        "timeslots": timeslots,
        "num_rooms": len(rooms),
        "num_events": len(events),
        "num_teachers": len(teachers),
        "seed": seed
    }
    return instance, stats


# ---------------- CLI ----------------
def _parse_bool(s: str) -> bool:
    return s.lower() not in ("0", "false", "no", "n")

def cli():
    import argparse
    p = argparse.ArgumentParser(description="Generador de instancias JSON para timetabling")
    p.add_argument("--out", "-o", default="instances/generated_instance.json", help="Ruta de salida JSON")
    p.add_argument("--timeslots", type=int, default=10)
    p.add_argument("--num_rooms", type=int, default=10)
    p.add_argument("--num_events", type=int, default=15)
    p.add_argument("--num_teachers", type=int, default=8)
    p.add_argument("--lab_ratio", type=float, default=0.25)
    p.add_argument("--min_capacity", type=int, default=15)
    p.add_argument("--max_capacity", type=int, default=60)
    p.add_argument("--min_students", type=int, default=10)
    p.add_argument("--max_students", type=int, default=50)
    p.add_argument("--max_unavail_room", type=int, default=4)
    p.add_argument("--max_unavail_event", type=int, default=3)
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--ensure_feasible", type=_parse_bool, default=True, help="Intentar garantizar factibilidad (True/False)")
    args = p.parse_args()

    inst, stats = generate_instance(path=args.out,
                                   timeslots=args.timeslots,
                                   num_rooms=args.num_rooms,
                                   num_events=args.num_events,
                                   num_teachers=args.num_teachers,
                                   lab_ratio=args.lab_ratio,
                                   min_capacity=args.min_capacity,
                                   max_capacity=args.max_capacity,
                                   min_students=args.min_students,
                                   max_students=args.max_students,
                                   max_unavail_room=args.max_unavail_room,
                                   max_unavail_event=args.max_unavail_event,
                                   seed=args.seed,
                                   ensure_feasible=args.ensure_feasible)
    print("Instancia generada:", stats)
    print("Fichero:", stats["path"])


if __name__ == "__main__":
    cli()
