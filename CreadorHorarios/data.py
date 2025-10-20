# data.py
"""
Estructuras de datos para el sistema de horarios académicos.
"""

from dataclasses import dataclass
from typing import List
import json

@dataclass
class Room:
	"""Representa una sala"""
	id: str
	capacity: int
	room_type: str  # "theory" o "lab"
	unavailable_slots: List[int]

@dataclass
class Event:
	"""Representa un evento (clase)"""
	id: str
	course_id: str
	teacher: str
	students: int
	room_type: str  # "theory" o "lab"
	unavailable_slots: List[int]

@dataclass
class Instance:
	"""Contiene toda la información del problema"""
	timeslots: int
	rooms: List[Room]
	events: List[Event]

def load_instance(path: str) -> Instance:
	"""Carga una instancia desde un archivo JSON"""
	with open(path, 'r', encoding='utf-8') as f:
		data = json.load(f)
	
	# Crear salas
	rooms = []
	for r in data['rooms']:
		room = Room(
			id=r['id'],
			capacity=r['capacity'],
			room_type=r['room_type'],
			unavailable_slots=r.get('unavailable_slots', [])
		)
		rooms.append(room)
	
	# Crear eventos
	events = []
	for e in data['events']:
		event = Event(
			id=e['id'],
			course_id=e.get('course_id', '?'),
			teacher=e['teacher'],
			students=e['students'],
			room_type=e['room_type'],
			unavailable_slots=e.get('unavailable_slots', [])
		)
		events.append(event)
	
	return Instance(
		timeslots=data['timeslots'],
		rooms=rooms,
		events=events
	)