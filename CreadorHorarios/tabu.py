# tabu.py

import random
import time
from typing import Optional, Dict, Tuple, List

class TabuSolver:
    """Algoritmo de Búsqueda Tabú para resolver horarios académicos"""
    
    def __init__(self, instance, max_iterations: int = 1000, tabu_tenure: int = 10, 
                 max_idle_iterations: int = 100, seed: Optional[int] = None):
        """Inicializa el solver de Búsqueda Tabú"""
        self.instance = instance
        self.max_iterations = max_iterations
        self.tabu_tenure = tabu_tenure
        self.max_idle_iterations = max_idle_iterations
        
        if seed is not None:
            random.seed(seed)
            
        # Estadísticas simples
        self.stats = {
            'iterations': 0,
            'best_cost': 999,
            'improvements': 0
        }
        
        # Precomputar posiciones válidas
        self.valid_positions = self._precompute_valid_positions()
    
    def _precompute_valid_positions(self):
        """Encuentra todas las posiciones válidas para cada evento"""
        valid_positions = []
        
        for event in self.instance.events:
            event_positions = []
            for ts in range(self.instance.timeslots):
                if ts in event.unavailable_slots:
                    continue
                    
                for room in self.instance.rooms:
                    if (ts in room.unavailable_slots or 
                        room.room_type != event.room_type or 
                        room.capacity < event.students):
                        continue
                    event_positions.append((ts, room.id))
            
            valid_positions.append(event_positions)
        
        return valid_positions
    
    def _generate_initial_solution(self) -> Dict[str, Tuple[int, str]]:
        """Genera una solución inicial simple"""
        assignment = {}
        used_teachers = {}  # (profesor, timeslot) -> True
        used_rooms = {}     # (sala, timeslot) -> True
        
        # Ordenar eventos por dificultad (menos opciones primero)
        event_difficulty = [(i, len(self.valid_positions[i])) for i in range(len(self.instance.events))]
        event_difficulty.sort(key=lambda x: x[1])
        
        for event_idx, _ in event_difficulty:
            event = self.instance.events[event_idx]
            assigned = False
            
            # Intentar asignar en orden aleatorio
            valid_pos = self.valid_positions[event_idx].copy()
            random.shuffle(valid_pos)
            
            for ts, room_id in valid_pos:
                if ((event.teacher, ts) not in used_teachers and 
                    (room_id, ts) not in used_rooms):
                    
                    assignment[event.id] = (ts, room_id)
                    used_teachers[(event.teacher, ts)] = True
                    used_rooms[(room_id, ts)] = True
                    assigned = True
                    break
            
            # Si no se puede asignar sin conflictos, asignar de todas formas
            if not assigned and self.valid_positions[event_idx]:
                ts, room_id = self.valid_positions[event_idx][0]
                assignment[event.id] = (ts, room_id)
        
        return assignment
    
    def _calculate_cost(self, assignment: Dict[str, Tuple[int, str]]) -> int:
        """Cuenta cuántos conflictos hay en la solución"""
        cost = 0
        teacher_conflicts = {}  # (profesor, timeslot) -> count
        room_conflicts = {}     # (sala, timeslot) -> count
        
        for event_id, (ts, room_id) in assignment.items():
            # Buscar el evento
            event = None
            for e in self.instance.events:
                if e.id == event_id:
                    event = e
                    break
            
            if event is None:
                cost += 1
                continue
            
            # Contar conflictos de profesor
            key = (event.teacher, ts)
            teacher_conflicts[key] = teacher_conflicts.get(key, 0) + 1
            if teacher_conflicts[key] > 1:
                cost += 1
            
            # Contar conflictos de sala
            key = (room_id, ts)
            room_conflicts[key] = room_conflicts.get(key, 0) + 1
            if room_conflicts[key] > 1:
                cost += 1
        
        return cost
    
    def _get_neighbors(self, assignment: Dict[str, Tuple[int, str]]) -> List[Tuple[str, int, str, int, str]]:
        """Genera movimientos posibles para mejorar la solución"""
        neighbors = []
        
        for event in self.instance.events:
            if event.id not in assignment:
                continue
                
            current_ts, current_room = assignment[event.id]
            event_idx = next(i for i, e in enumerate(self.instance.events) if e.id == event.id)
            
            # Generar movimientos a otras posiciones válidas
            for new_ts, new_room in self.valid_positions[event_idx]:
                if new_ts != current_ts or new_room != current_room:
                    neighbors.append((event.id, current_ts, current_room, new_ts, new_room))
        
        return neighbors
    
    def _is_tabu(self, move: Tuple[str, int, str, int, str], tabu_list: List, 
                 current_iteration: int) -> bool:
        """Verifica si un movimiento está en la lista tabú"""
        event_id, old_ts, old_room, new_ts, new_room = move
        
        for tabu_move in tabu_list:
            if (tabu_move[0] == event_id and 
                tabu_move[1] == old_ts and 
                tabu_move[2] == old_room and
                tabu_move[3] == new_ts and 
                tabu_move[4] == new_room and
                current_iteration - tabu_move[5] < self.tabu_tenure):
                return True
        
        return False
    
    def _apply_move(self, assignment: Dict[str, Tuple[int, str]], 
                   move: Tuple[str, int, str, int, str]) -> Dict[str, Tuple[int, str]]:
        """Aplica un movimiento a la asignación"""
        event_id, old_ts, old_room, new_ts, new_room = move
        new_assignment = assignment.copy()
        new_assignment[event_id] = (new_ts, new_room)
        return new_assignment
    
    def solve(self) -> Optional[Dict[str, Tuple[int, str]]]:
        """Ejecuta el algoritmo de Búsqueda Tabú"""
        start_time = time.perf_counter()
        
        # Generar solución inicial
        current_solution = self._generate_initial_solution()
        best_solution = current_solution.copy()
        best_cost = self._calculate_cost(best_solution)
        
        if best_cost == 0:
            return best_solution
        
        # Inicializar lista tabú
        tabu_list = []
        idle_iterations = 0
        
        print(f"Iniciando Búsqueda Tabú...")
        print(f"Solución inicial: {best_cost} conflictos")
        
        for iteration in range(self.max_iterations):
            self.stats['iterations'] = iteration + 1
            
            # Generar vecinos
            neighbors = self._get_neighbors(current_solution)
            if not neighbors:
                break
            
            # Encontrar el mejor movimiento no tabú
            best_move = None
            best_move_cost = 999
            best_move_solution = None
            
            for move in neighbors:
                if self._is_tabu(move, tabu_list, iteration):
                    continue
                
                # Aplicar movimiento y evaluar
                neighbor_solution = self._apply_move(current_solution, move)
                neighbor_cost = self._calculate_cost(neighbor_solution)
                
                if neighbor_cost < best_move_cost:
                    best_move = move
                    best_move_cost = neighbor_cost
                    best_move_solution = neighbor_solution
            
            # Si no hay movimientos válidos, seleccionar el mejor tabú
            if best_move is None and neighbors:
                for move in neighbors:
                    neighbor_solution = self._apply_move(current_solution, move)
                    neighbor_cost = self._calculate_cost(neighbor_solution)
                    
                    if neighbor_cost < best_move_cost:
                        best_move = move
                        best_move_cost = neighbor_cost
                        best_move_solution = neighbor_solution
            
            if best_move is None:
                break
            
            # Aplicar el mejor movimiento
            current_solution = best_move_solution
            current_cost = best_move_cost
            
            # Actualizar mejor solución global
            if current_cost < best_cost:
                best_solution = current_solution.copy()
                best_cost = current_cost
                self.stats['improvements'] += 1
                idle_iterations = 0
                
                if best_cost == 0:
                    print(f"¡Solución factible encontrada en iteración {iteration + 1}!")
                    break
            else:
                idle_iterations += 1
            
            # Agregar movimiento a la lista tabú
            event_id, old_ts, old_room, new_ts, new_room = best_move
            tabu_list.append((event_id, old_ts, old_room, new_ts, new_room, iteration))
            
            # Limpiar lista tabú (remover movimientos antiguos)
            tabu_list = [tm for tm in tabu_list 
                        if iteration - tm[5] < self.tabu_tenure]
            
            # Criterio de parada por inactividad
            if idle_iterations >= self.max_idle_iterations:
                print(f"Parando por inactividad después de {idle_iterations} iteraciones")
                break
            
            # Mostrar progreso cada 100 iteraciones
            if (iteration + 1) % 100 == 0:
                print(f"Iteración {iteration + 1}: Mejor costo = {best_cost}, "
                      f"Actual = {current_cost}")
        
        self.stats['best_cost'] = best_cost
        execution_time = time.perf_counter() - start_time
        print(f"Búsqueda Tabú completada:")
        print(f"  - Iteraciones: {self.stats['iterations']}")
        print(f"  - Mejor costo: {best_cost}")
        print(f"  - Mejoras: {self.stats['improvements']}")
        print(f"  - Tiempo de ejecución: {execution_time:.4f} segundos")
        
        return best_solution if best_cost == 0 else None
