import json
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest


ARREL = Path(__file__).resolve().parent.parent


@pytest.fixture
def aplicacio(tmp_path):
    directori_src = tmp_path / "src"
    directori_src.mkdir()
    shutil.copy2(ARREL / "src" / "models.py", directori_src / "models.py")
    shutil.copy2(ARREL / "src" / "tasks_app.py", directori_src / "tasks_app.py")
    return tmp_path


def executar(aplicacio, *arguments):
    return subprocess.run(
        [sys.executable, "src/tasks_app.py", *arguments],
        cwd=aplicacio,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_gs01_creacio_correcta(aplicacio):
    resultat = executar(aplicacio, "add", "--title", "Pràctica 1", "--subject", "RS")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == "Tasca [ID: 1] creada amb èxit\n"

    fitxer = aplicacio / "data" / "tasks.json"
    assert fitxer.exists()
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]


def test_gs02_llistat_buit(aplicacio):
    resultat = executar(aplicacio, "list")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == "Registre de tasques buit.\n"

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == []


def test_gs03_llistat_amb_registres(aplicacio):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir()
    (directori_dades / "tasks.json").write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "títol": "Pràctica 1",
                    "assignatura": "RS",
                    "estat": "pendent",
                },
                {
                    "id": 2,
                    "títol": "Examen parcial",
                    "assignatura": "SO",
                    "estat": "pendent",
                },
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    resultat = executar(aplicacio, "list")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == (
        "[1] Pràctica 1 (RS) - estat: pendent\n"
        "[2] Examen parcial (SO) - estat: pendent\n"
    )


def test_gs04_creacio_amb_data_limit(aplicacio):
    resultat = executar(
        aplicacio,
        "add",
        "--title",
        "Pràctica 2",
        "--subject",
        "RS",
        "--due",
        "2027-01-15",
    )

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == "Tasca [ID: 1] creada amb èxit\n"

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 2",
            "assignatura": "RS",
            "estat": "pendent",
            "data_limit": "2027-01-15",
        }
    ]

    llistat = executar(aplicacio, "list")
    assert llistat.returncode == 0
    assert llistat.stderr == ""
    assert llistat.stdout == "[1] Pràctica 2 (RS) - estat: pendent - data límit: 2027-01-15\n"


def test_gs09_add_data_incorrecta(aplicacio):
    resultat = executar(
        aplicacio,
        "add",
        "--title",
        "Pràctica 3",
        "--subject",
        "RS",
        "--due",
        "2027-02-30",
    )

    assert resultat.returncode == 1
    assert "Error" in resultat.stderr
    assert resultat.stdout == ""

    fitxer = aplicacio / "data" / "tasks.json"
    if fitxer.exists():
        assert json.loads(fitxer.read_text(encoding="utf-8")) == []
    else:
        assert not fitxer.exists()


def crear_tasca_pendent(aplicacio):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir(exist_ok=True)
    tasques = [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]
    (directori_dades / "tasks.json").write_text(
        json.dumps(tasques, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def test_gs05_modificacio_tasca(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(
        aplicacio,
        "edit",
        "--id",
        "1",
        "--title",
        "Examen",
        "--subject",
        "SO",
        "--due",
        "2027-01-20",
        "--status",
        "pendent",
    )

    assert resultat.returncode == 0
    assert resultat.stderr == ""

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Examen",
            "assignatura": "SO",
            "estat": "pendent",
            "data_limit": "2027-01-20",
        }
    ]


def test_gs05_modificacio_un_sol_atribut_conserva_la_resta(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(aplicacio, "edit", "--id", "1", "--title", "Examen")

    assert resultat.returncode == 0
    assert resultat.stderr == ""

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Examen",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]


def test_gs09_edit_data_incorrecta(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(aplicacio, "edit", "--id", "1", "--due", "2027-02-30")

    assert resultat.returncode == 1
    assert "Error" in resultat.stderr

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]


def test_gs09_edit_estat_invalid(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(aplicacio, "edit", "--id", "1", "--status", "invalid")

    assert resultat.returncode == 1
    assert "Error" in resultat.stderr

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]


def test_gs09_edit_id_inexistent(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(aplicacio, "edit", "--id", "99", "--title", "Altra")

    assert resultat.returncode == 1
    assert "Error" in resultat.stderr

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]


def test_gs06_complecio_tasca(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(aplicacio, "complete", "--id", "1")

    assert resultat.returncode == 0
    assert resultat.stderr == ""

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "completada",
        }
    ]


def test_gs06_complecio_conserva_data_limit(aplicacio):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir()
    data_limit = (date.today() + timedelta(days=3)).isoformat()
    (directori_dades / "tasks.json").write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "títol": "Pràctica 1",
                    "assignatura": "RS",
                    "estat": "pendent",
                    "data_limit": data_limit,
                }
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    resultat = executar(aplicacio, "complete", "--id", "1")

    assert resultat.returncode == 0
    assert resultat.stderr == ""

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "completada",
            "data_limit": data_limit,
        }
    ]


def test_gs09_complete_id_inexistent(aplicacio):
    crear_tasca_pendent(aplicacio)

    resultat = executar(aplicacio, "complete", "--id", "99")

    assert resultat.returncode == 1
    assert "Error" in resultat.stderr

    fitxer = aplicacio / "data" / "tasks.json"
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {
            "id": 1,
            "títol": "Pràctica 1",
            "assignatura": "RS",
            "estat": "pendent",
        }
    ]


def test_gs07_tasca_caducada(aplicacio):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir()
    ahir = (date.today() - timedelta(days=1)).isoformat()
    (directori_dades / "tasks.json").write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "títol": "Pràctica 1",
                    "assignatura": "RS",
                    "estat": "pendent",
                    "data_limit": ahir,
                }
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    resultat = executar(aplicacio, "list")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert f"data límit: {ahir}" in resultat.stdout
    assert "[CADUCADA]" in resultat.stdout
    assert "[URGENT]" not in resultat.stdout


def test_gs08_tasques_urgents(aplicacio):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir()
    avui = date.today()
    tasques = [
        {
            "id": 1,
            "títol": "Avui",
            "assignatura": "RS",
            "estat": "pendent",
            "data_limit": avui.isoformat(),
        },
        {
            "id": 2,
            "títol": "Dins de sis",
            "assignatura": "RS",
            "estat": "pendent",
            "data_limit": (avui + timedelta(days=6)).isoformat(),
        },
        {
            "id": 3,
            "títol": "Dins de set",
            "assignatura": "RS",
            "estat": "pendent",
            "data_limit": (avui + timedelta(days=7)).isoformat(),
        },
    ]
    (directori_dades / "tasks.json").write_text(
        json.dumps(tasques, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    resultat = executar(aplicacio, "list")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    linies = resultat.stdout.strip().splitlines()
    assert "[URGENT]" in linies[0]
    assert "[URGENT]" in linies[1]
    assert "[URGENT]" not in linies[2]


def test_gs10_sense_indicadors(aplicacio):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir()
    ahir = (date.today() - timedelta(days=1)).isoformat()
    avui = date.today().isoformat()
    tasques = [
        {
            "id": 1,
            "títol": "Completada",
            "assignatura": "RS",
            "estat": "completada",
            "data_limit": ahir,
        },
        {
            "id": 2,
            "títol": "Antiga sense data",
            "assignatura": "SO",
            "estat": "pendent",
        },
        {
            "id": 3,
            "títol": "Completada dins del termini",
            "assignatura": "SO",
            "estat": "completada",
            "data_limit": avui,
        },
    ]
    (directori_dades / "tasks.json").write_text(
        json.dumps(tasques, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    resultat = executar(aplicacio, "list")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert "[CADUCADA]" not in resultat.stdout
    assert "[URGENT]" not in resultat.stdout


def escriure_tasques(aplicacio, tasques):
    directori_dades = aplicacio / "data"
    directori_dades.mkdir(exist_ok=True)
    (directori_dades / "tasks.json").write_text(
        json.dumps(tasques, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def test_gs11_resum_de_tasques(aplicacio):
    avui = date.today()
    escriure_tasques(
        aplicacio,
        [
            {
                "id": 1,
                "títol": "Caducada",
                "assignatura": "RS",
                "estat": "pendent",
                "data_limit": (avui - timedelta(days=1)).isoformat(),
            },
            {
                "id": 2,
                "títol": "Urgent",
                "assignatura": "RS",
                "estat": "pendent",
                "data_limit": avui.isoformat(),
            },
            {
                "id": 3,
                "títol": "Pendent",
                "assignatura": "SO",
                "estat": "pendent",
            },
            {
                "id": 4,
                "títol": "Completada",
                "assignatura": "SO",
                "estat": "completada",
            },
            {
                "id": 5,
                "títol": "Completada antiga",
                "assignatura": "BD",
                "estat": "completada",
                "data_limit": (avui - timedelta(days=5)).isoformat(),
            },
        ],
    )

    resultat = executar(aplicacio, "list", "--summary")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == (
        "Total: 5\n"
        "Pendents: 3\n"
        "Completades: 2\n"
        "Caducades: 1\n"
        "Urgents: 1\n"
    )


def test_gs12_filtratge_per_assignatura(aplicacio):
    escriure_tasques(
        aplicacio,
        [
            {
                "id": 1,
                "títol": "Pràctica 1",
                "assignatura": "RS",
                "estat": "pendent",
            },
            {
                "id": 2,
                "títol": "Pràctica 2",
                "assignatura": "RS",
                "estat": "pendent",
            },
            {
                "id": 3,
                "títol": "Examen parcial",
                "assignatura": "SO",
                "estat": "pendent",
            },
        ],
    )

    resultat = executar(aplicacio, "list", "--subject", "RS")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == (
        "[1] Pràctica 1 (RS) - estat: pendent\n"
        "[2] Pràctica 2 (RS) - estat: pendent\n"
    )


def test_gs13_cerca_per_paraula_clau(aplicacio):
    escriure_tasques(
        aplicacio,
        [
            {
                "id": 1,
                "títol": "Examen parcial",
                "assignatura": "SO",
                "estat": "pendent",
            },
            {
                "id": 2,
                "títol": "Pràctica 1",
                "assignatura": "RS",
                "estat": "pendent",
            },
        ],
    )

    resultat = executar(aplicacio, "list", "--keyword", "examen")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == "[1] Examen parcial (SO) - estat: pendent\n"


def test_gs14_filtre_sense_resultats(aplicacio):
    escriure_tasques(
        aplicacio,
        [
            {
                "id": 1,
                "títol": "Pràctica 1",
                "assignatura": "RS",
                "estat": "pendent",
            }
        ],
    )

    resultat = executar(aplicacio, "list", "--subject", "BD")

    assert resultat.returncode == 0
    assert resultat.stderr == ""
    assert resultat.stdout == "No s'han trobat tasques per a l'assignatura 'BD'.\n"


def test_rf16_cerques_sense_distingir_majuscules(aplicacio):
    escriure_tasques(
        aplicacio,
        [
            {
                "id": 1,
                "títol": "Pràctica 1",
                "assignatura": "RS",
                "estat": "pendent",
            },
            {
                "id": 2,
                "títol": "Examen parcial",
                "assignatura": "SO",
                "estat": "pendent",
            },
        ],
    )

    per_assignatura = executar(aplicacio, "list", "--subject", "rs")
    assert per_assignatura.returncode == 0
    assert per_assignatura.stdout == "[1] Pràctica 1 (RS) - estat: pendent\n"

    per_paraula = executar(aplicacio, "list", "--keyword", "EXAMEN")
    assert per_paraula.returncode == 0
    assert per_paraula.stdout == "[2] Examen parcial (SO) - estat: pendent\n"
