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


def validar_estat(estat):
    if estat not in (Task.ESTAT_PENDENT, Task.ESTAT_COMPLETADA):
        raise ValueError("Error: L'estat ha de ser 'pendent' o 'completada'.")
    return estat


def editar_tasca(id_tasca, ruta, titol=None, assignatura=None, estat=None,
                 data_limit=None):
    tasques = carregar_tasques(ruta)
    index = next(
        (i for i, dades in enumerate(tasques)
         if int(dades.get("id", 0)) == int(id_tasca)),
        None,
    )
    if index is None:
        raise ValueError(f"Error: No existeix cap tasca amb l'ID {id_tasca}.")
    if estat is not None:
        validar_estat(estat)
    if data_limit is not None:
        validar_data_limit(data_limit)

    tasca = Task.from_dict(tasques[index])
    if titol is not None:
        tasca.titol = titol
    if assignatura is not None:
        tasca.assignatura = assignatura
    if estat is not None:
        tasca.estat = estat
    if data_limit is not None:
        tasca.data_limit = data_limit

    tasques[index] = tasca.to_dict()
    desar_tasques(ruta, tasques)
    print(f"Tasca [ID: {tasca.id}] modificada amb èxit")


def completar_tasca(id_tasca, ruta):
    tasques = carregar_tasques(ruta)
    index = next(
        (i for i, dades in enumerate(tasques)
         if int(dades.get("id", 0)) == int(id_tasca)),
        None,
    )
    if index is None:
        raise ValueError(f"Error: No existeix cap tasca amb l'ID {id_tasca}.")

    tasca = Task.from_dict(tasques[index])
    tasca.estat = Task.ESTAT_COMPLETADA
    tasques[index] = tasca.to_dict()
    desar_tasques(ruta, tasques)
    print(f"Tasca [ID: {tasca.id}] completada amb èxit")


def mostrar_resum(ruta):
    tasques = [Task.from_dict(dades) for dades in carregar_tasques(ruta)]
    total = len(tasques)
    pendents = sum(1 for tasca in tasques if tasca.estat == Task.ESTAT_PENDENT)
    completades = sum(1 for tasca in tasques if tasca.estat == Task.ESTAT_COMPLETADA)
    caducades = sum(1 for tasca in tasques if tasca.es_caducada())
    urgents = sum(1 for tasca in tasques if tasca.es_urgent())
    print(f"Total: {total}")
    print(f"Pendents: {pendents}")
    print(f"Completades: {completades}")
    print(f"Caducades: {caducades}")
    print(f"Urgents: {urgents}")


def llistar_tasques(ruta, resum=False, assignatura=None, paraula_clau=None):
    if resum:
        mostrar_resum(ruta)
        return
    tasques = [Task.from_dict(dades) for dades in carregar_tasques(ruta)]
    if assignatura is not None:
        tasques = [
            tasca
            for tasca in tasques
            if tasca.assignatura.lower() == assignatura.lower()
        ]
    if paraula_clau is not None:
        tasques = [
            tasca
            for tasca in tasques
            if paraula_clau.lower() in tasca.titol.lower()
        ]
    if not tasques:
        if paraula_clau is not None:
            print(f"No s'han trobat tasques amb la paraula clau '{paraula_clau}'.")
            return
        if assignatura is not None:
            print(f"No s'han trobat tasques per a l'assignatura '{assignatura}'.")
            return
        print("Registre de tasques buit.")
        return
    for tasca in tasques:
        print(tasca)


def construir_parser():
    parser = argparse.ArgumentParser(description="Gestiona les tasques acadèmiques.")
    subparsers = parser.add_subparsers(dest="comanda", required=True)

    parser_add = subparsers.add_parser("add", help="Crea una nova tasca.")
    parser_add.add_argument("--title", required=True, help="Títol de la tasca.")
    parser_add.add_argument("--subject", required=True, help="Assignatura de la tasca.")
    parser_add.add_argument("--due", help="Data límit de la tasca (YYYY-MM-DD).")

    parser_edit = subparsers.add_parser("edit", help="Modifica una tasca existent.")
    parser_edit.add_argument("--id", type=int, required=True, help="ID de la tasca.")
    parser_edit.add_argument("--title", help="Nou títol de la tasca.")
    parser_edit.add_argument("--subject", help="Nova assignatura de la tasca.")
    parser_edit.add_argument("--status", help="Nou estat (pendent o completada).")
    parser_edit.add_argument("--due", help="Nova data límit (YYYY-MM-DD).")

    parser_complete = subparsers.add_parser(
        "complete", help="Marca una tasca com a completada."
    )
    parser_complete.add_argument("--id", type=int, required=True, help="ID de la tasca.")

    parser_list = subparsers.add_parser("list", help="Mostra totes les tasques.")
    parser_list.add_argument(
        "--summary", action="store_true", help="Mostra un resum de les tasques."
    )
    parser_list.add_argument(
        "--subject", help="Filtra les tasques per assignatura."
    )
    parser_list.add_argument(
        "--keyword", help="Cerca tasques per paraula clau del títol."
    )
    return parser


def main(argv=None):
    arguments = construir_parser().parse_args(argv)
    ruta = obtenir_ruta_dades()
    try:
        if arguments.comanda == "add":
            afegir_tasca(arguments.title, arguments.subject, ruta, getattr(arguments, "due", None))
        elif arguments.comanda == "edit":
            editar_tasca(
                arguments.id,
                ruta,
                titol=arguments.title,
                assignatura=arguments.subject,
                estat=arguments.status,
                data_limit=arguments.due,
            )
        elif arguments.comanda == "complete":
            completar_tasca(arguments.id, ruta)
        elif arguments.comanda == "list":
            llistar_tasques(
                ruta,
                resum=arguments.summary,
                assignatura=arguments.subject,
                paraula_clau=arguments.keyword,
            )
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
