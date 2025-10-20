# main.py
"""
Sistema de Resolución de Horarios Académicos
============================================

Este programa resuelve el problema de asignación de horarios académicos usando
algoritmos de búsqueda como A* y Búsqueda Tabú.

Uso básico:
    python main.py                    # Usar A* con instancia por defecto
    python main.py --solver tabu      # Usar Búsqueda Tabú
    python main.py -i mi_archivo.json # Usar archivo específico
"""

import argparse
import time
from pathlib import Path
from data import load_instance
from astar import AStarSolver
from tabu import TabuSolver
from utils import pretty_assignment, validate_solution, print_solution_stats

def main():
    # Configuración básica
    repo_dir = Path(__file__).resolve().parent
    default_instance = repo_dir / "generated_instance.json"

    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(description="Resolutor de Horarios Académicos")
    
    parser.add_argument("-i", "--instance", default=str(default_instance),
                       help="Archivo JSON con la instancia")
    parser.add_argument("-s", "--solver", choices=["astar", "tabu"], default="astar",
                       help="Algoritmo a usar: astar o tabu")
    parser.add_argument("--time-limit", type=float, help="Límite de tiempo para A* (segundos)")
    parser.add_argument("--max-iter", type=int, default=1000,
                       help="Máximo iteraciones para Búsqueda Tabú")
    parser.add_argument("--tabu-tenure", type=int, default=10,
                       help="Duración de la lista tabú")
    parser.add_argument("--seed", type=int, help="Semilla para reproducibilidad")
    parser.add_argument("-v", "--verbose", action="store_true",
                       help="Mostrar información detallada")

    args = parser.parse_args()

    # Verificar que el archivo existe
    inst_path = Path(args.instance)
    if not inst_path.is_absolute():
        inst_path = (repo_dir / inst_path).resolve()

    if not inst_path.exists():
        print(f"ERROR: No se encontró el archivo: {inst_path}")
        print("Coloca 'generated_instance.json' en el mismo directorio o usa -i archivo.json")
        return

    # Cargar la instancia
    try:
        print(f"Cargando: {inst_path.name}")
        inst = load_instance(str(inst_path))
        print(f"Instancia cargada: {len(inst.events)} eventos, {len(inst.rooms)} salas")
    except Exception as e:
        print(f"ERROR al cargar: {e}")
        return

    # Crear el solver
    print(f"\nUsando algoritmo: {args.solver}")
    
    if args.solver == "astar":
        solver = AStarSolver(inst)
    else:  # tabu
        solver = TabuSolver(inst, max_iterations=args.max_iter, 
                          tabu_tenure=args.tabu_tenure, seed=args.seed)

    # Resolver
    print("Iniciando resolución...")
    start_time = time.perf_counter()
    
    if args.solver == "astar":
        sol = solver.solve(time_limit=args.time_limit)
    else:
        sol = solver.solve()
    
    execution_time = time.perf_counter() - start_time

    # Mostrar resultados
    print(f"\n{'='*50}")
    print("RESULTADOS")
    print(f"{'='*50}")
    
    if sol is None:
        print("No se encontró solución factible")
        print("Intenta usar --solver tabu o generar una nueva instancia")
    else:
        print("¡Solución encontrada!")
        print(f"Tiempo: {execution_time:.4f} segundos")
        
        # Validar
        conflicts = validate_solution(inst, sol)
        if conflicts == 0:
            print("Solución válida: 0 conflictos")
        else:
            print(f"Advertencia: {conflicts} conflictos")
        
        # Estadísticas
        print_solution_stats(inst, sol)
        
        # Mostrar asignación si se solicita
        if args.verbose:
            print(f"\nASIGNACIÓN DETALLADA:")
            print(pretty_assignment(sol))
        else:
            print("Usa --verbose para ver la asignación completa")

if __name__ == "__main__":
    main()
