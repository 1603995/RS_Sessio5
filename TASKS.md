# TASKS.md - Tasks_app

## Increment 1: MVP - Creació i Llistat de Tasques

Objectiu: Tenir una versió CLI funcional per afegir i consultar tasques en JSON.

### Tasques d'Execució:

- [x] Tasca 1.1: Crear estructura de directoris (`src/`, `test/`, `data/`) i fitxer `data/tasks.json` inicial. (Requisits RF-01 i RF-02) 

- [x] Tasca 1.2: Implementar model de dades `Task` a `src/models.py` amb mètodes de serialització JSON.

- [x] Tasca 1.3: Desenvolupar Tasks_app a `src/tasks_app.py` amb opcions `add` i `list`.(Requisits RF-03 i RF-04)

- [x] Tasca 1.4: Crear test d'integració a `test/test_tasks_app.py` segons els escenaris GS-01, GS-02 i GS-03.

- [x] Tasca 1.5: Validar execució amb OpenCode i verificar que tots els tests passen (`python3 -m pytest test`).

## Increment 2: Gestió de tasques
Objectiu: Gestionar dates límit, modificar i completar tasques i identificar les caducades i urgents.

### Tasques d'Execució
- [x] Tasca 2.1: Ampliar el model Task i la serialització JSON amb la data límit opcional. (RF-11, GS-10)
- [x] Tasca 2.2: Afegir i validar el paràmetre `--due` al comandament `add`. (RF-05, RF-10, GS-04, GS-09)
- [x] Tasca 2.3: Implementar `edit --id` amb validació dels atributs i persistència dels canvis. (RF-06, RF-10, RF-11, GS-05, GS-09)
- [x] Tasca 2.4: Implementar `complete --id` amb validació de l'identificador i persistència. (RF-07, RF-10, RF-11, GS-06, GS-09)
- [x] Tasca 2.5: Ampliar `list` per mostrar la data límit i l'indicador `[CADUCADA]`. (RF-05, RF-08, GS-04, GS-07)
- [x] Tasca 2.6: Incorporar l'indicador `[URGENT]` i excloure les tasques completades o sense data límit dels indicadors. (RF-09, GS-08, GS-10)
- [ ] Tasca 2.7: Completar les proves dels escenaris GS-04 a GS-10 i verificar tots els tests amb `python3 -m pytest test`.
