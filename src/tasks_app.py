import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    from models import Task
except ImportError:
    from src.models import Task


RUTA_DADES = Path(__file__).resolve().parent.parent / "data" / "tasks.json"


def obtenir_ruta_dades():
    return RUTA_DADES


def inicialitzar_fitxer(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if not ruta.exists():
        ruta.write_text("[]\n", encoding="utf-8")


def desar_tasques(ruta, tasques):
    with ruta.open("w", encoding="utf-8") as fitxer:
        json.dump(tasques, fitxer, ensure_ascii=False, indent=2)
        fitxer.write("\n")


def carregar_tasques(ruta):
    inicialitzar_fitxer(ruta)
    contingut = ruta.read_text(encoding="utf-8").strip()
    if not contingut:
        desar_tasques(ruta, [])
        return []
    dades = json.loads(contingut)
    if not isinstance(dades, list):
        raise ValueError("El fitxer de tasques ha de contenir una llista JSON.")
    return dades


def seguent_id(tasques):
    return max((int(tasca.get("id", 0)) for tasca in tasques), default=0) + 1


def validar_data_limit(data_limit):
    if data_limit is None:
        return None
    try:
        datetime.strptime(data_limit, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Error: La data límit ha de tenir el format YYYY-MM-DD i ser vàlida.")
    return data_limit


def afegir_tasca(titol, assignatura, ruta, data_limit=None):
    data_limit = validar_data_limit(data_limit)
    tasques = carregar_tasques(ruta)
    tasca = Task(seguent_id(tasques), titol, assignatura, data_limit=data_limit)
    tasques.append(tasca.to_dict())
    desar_tasques(ruta, tasques)
    print(f"Tasca [ID: {tasca.id}] creada amb èxit")


def llistar_tasques(ruta):
    tasques = carregar_tasques(ruta)
    if not tasques:
        print("Registre de tasques buit.")
        return
    for dades in tasques:
        print(Task.from_dict(dades))


def construir_parser():
    parser = argparse.ArgumentParser(description="Gestiona les tasques acadèmiques.")
    subparsers = parser.add_subparsers(dest="comanda", required=True)

    parser_add = subparsers.add_parser("add", help="Crea una nova tasca.")
    parser_add.add_argument("--title", required=True, help="Títol de la tasca.")
    parser_add.add_argument("--subject", required=True, help="Assignatura de la tasca.")
    parser_add.add_argument("--due", help="Data límit de la tasca (YYYY-MM-DD).")

    subparsers.add_parser("list", help="Mostra totes les tasques.")
    return parser


def main(argv=None):
    arguments = construir_parser().parse_args(argv)
    ruta = obtenir_ruta_dades()
    try:
        if arguments.comanda == "add":
            afegir_tasca(arguments.title, arguments.subject, ruta, getattr(arguments, "due", None))
        elif arguments.comanda == "list":
            llistar_tasques(ruta)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
