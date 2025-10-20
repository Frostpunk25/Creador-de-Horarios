# astar.py
"""
Algoritmo A* para resolver horarios académicos.
A* es una búsqueda informada que encuentra la solución óptima.
"""

import heapq
import time
from typing import Optional, Dict, Tuple, List

class AStarSolver:
	def __init__(self, instance):
		"""Inicializa el solver A*"""
		self.instance = instance
		self.num_events = len(instance.events)
		
		# Precomputar posiciones válidas
		self.valid_positions = self._precompute_valid_positions()
		
		# Ordenar eventos por dificultad (menos opciones primero)
		self.event_order = sorted(range(self.num_events), 
								 key=lambda i: len(self.valid_positions[i]))
		
		# Estadísticas simples
		self.stats = {
			'nodes_expanded': 0,
			'nodes_generated': 0
		}
	
	def _precompute_valid_positions(self) -> List[List[Tuple[int, int]]]:
		"""Encuentra todas las posiciones válidas para cada evento"""
		valid_positions = []
		
		for event in self.instance.events:
			event_positions = []
			
			for timeslot in range(self.instance.timeslots):
				if timeslot in event.unavailable_slots:
					continue
				
				for room_idx, room in enumerate(self.instance.rooms):
					if (timeslot in room.unavailable_slots or
						room.room_type != event.room_type or
						room.capacity < event.students):
						continue
					
					event_positions.append((timeslot, room_idx))
			
			valid_positions.append(event_positions)
		
		return valid_positions

	def solve(self, time_limit: Optional[float] = None) -> Optional[Dict[str, Tuple[int, str]]]:
		"""Ejecuta el algoritmo A*"""
		start_time = time.perf_counter()
		
		# Funciones auxiliares
		num_rooms = len(self.instance.rooms)
		
		def encode_position(timeslot: int, room_idx: int) -> int:
			return timeslot * num_rooms + room_idx
		
		def decode_position(code: int) -> Tuple[int, int]:
			return (code // num_rooms, code % num_rooms)
		
		def calculate_f_score(state: Tuple[int, ...]) -> int:
			assigned_count = sum(1 for x in state if x != -1)
			return self.num_events - assigned_count
		
		# Inicializar búsqueda
		initial_state = tuple([-1] * self.num_events)
		open_list = []
		visited = set()
		
		initial_f = calculate_f_score(initial_state)
		heapq.heappush(open_list, (initial_f, 0, initial_state))
		visited.add(initial_state)
		
		tie_breaker = 1
		self.stats['nodes_generated'] = 1
		
		print(f"Iniciando A* con {self.num_events} eventos...")
		
		while open_list:
			# Verificar límite de tiempo
			if time_limit and (time.perf_counter() - start_time) > time_limit:
				print(f"Límite de tiempo alcanzado ({time_limit}s)")
				break
			
			# Extraer nodo con menor f_score
			f_score, _, current_state = heapq.heappop(open_list)
			self.stats['nodes_expanded'] += 1
			
			# Verificar si es estado meta
			if all(x != -1 for x in current_state):
				# Construir asignación
				assignment = {}
				for event_idx, position_code in enumerate(current_state):
					timeslot, room_idx = decode_position(position_code)
					event = self.instance.events[event_idx]
					room = self.instance.rooms[room_idx]
					assignment[event.id] = (timeslot, room.id)
				
				elapsed = time.perf_counter() - start_time
				print(f"Solución encontrada en {elapsed:.4f}s")
				print(f"Nodos expandidos: {self.stats['nodes_expanded']}")
				return assignment
			
			# Encontrar próximo evento a asignar
			next_event_idx = None
			for event_idx in self.event_order:
				if current_state[event_idx] == -1:
					next_event_idx = event_idx
					break
			
			if next_event_idx is None:
				continue
			
			# Construir lookup de conflictos
			teacher_conflicts = set()
			room_conflicts = set()
			
			for event_idx, position_code in enumerate(current_state):
				if position_code == -1:
					continue
				
				timeslot, room_idx = decode_position(position_code)
				event = self.instance.events[event_idx]
				teacher_conflicts.add((event.teacher, timeslot))
				room_conflicts.add((room_idx, timeslot))
			
			# Generar sucesores válidos
			next_event = self.instance.events[next_event_idx]
			valid_positions = self.valid_positions[next_event_idx]
			
			for timeslot, room_idx in valid_positions:
				# Verificar conflictos
				if (next_event.teacher, timeslot) in teacher_conflicts:
					continue
				if (room_idx, timeslot) in room_conflicts:
					continue
				
				# Crear nuevo estado
				new_state = list(current_state)
				new_state[next_event_idx] = encode_position(timeslot, room_idx)
				new_state = tuple(new_state)
				
				# Evitar estados ya visitados
				if new_state in visited:
					continue
				
				# Agregar a cola de prioridad
				new_f_score = calculate_f_score(new_state)
				heapq.heappush(open_list, (new_f_score, tie_breaker, new_state))
				visited.add(new_state)
				tie_breaker += 1
				self.stats['nodes_generated'] += 1
			
			# Mostrar progreso cada 1000 nodos
			if self.stats['nodes_expanded'] % 1000 == 0:
				elapsed = time.perf_counter() - start_time
				print(f"Progreso: {self.stats['nodes_expanded']} nodos expandidos, {elapsed:.2f}s")
		
		elapsed = time.perf_counter() - start_time
		print(f"No se encontró solución factible")
		print(f"Nodos expandidos: {self.stats['nodes_expanded']}")
		print(f"Tiempo total: {elapsed:.4f}s")
		
		return None