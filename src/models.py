import json
from datetime import date, datetime


class Task:
    ESTAT_PENDENT = "pendent"
    ESTAT_COMPLETADA = "completada"

    def __init__(
        self, id, titol=None, assignatura=None, estat=None, data_limit=None, **kwargs
    ):
        self.id = int(id)
        self.titol = titol if titol is not None else kwargs.get("title", "")
        self.assignatura = (
            assignatura if assignatura is not None else kwargs.get("subject", "")
        )
        self.estat = (
            estat if estat is not None else kwargs.get("status", self.ESTAT_PENDENT)
        )
        self.data_limit = (
            data_limit
            if data_limit is not None
            else kwargs.get("data_limit", kwargs.get("due"))
        )

    @property
    def title(self):
        return self.titol

    @property
    def subject(self):
        return self.assignatura

    @property
    def status(self):
        return self.estat

    @property
    def due(self):
        return self.data_limit

    def to_dict(self):
        dades = {
            "id": self.id,
            "títol": self.titol,
            "assignatura": self.assignatura,
            "estat": self.estat,
        }
        if self.data_limit:
            dades["data_limit"] = self.data_limit
        return dades

    @classmethod
    def from_dict(cls, dades):
        return cls(
            id=dades["id"],
            titol=dades.get("títol", dades.get("title", "")),
            assignatura=dades.get("assignatura", dades.get("subject", "")),
            estat=dades.get("estat", dades.get("status", cls.ESTAT_PENDENT)),
            data_limit=dades.get("data_limit", dades.get("due")),
        )

    def to_json(self):
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_json(cls, cadena):
        if isinstance(cadena, dict):
            return cls.from_dict(cadena)
        return cls.from_dict(json.loads(cadena))

    def es_caducada(self, avui=None):
        if self.estat != self.ESTAT_PENDENT or not self.data_limit:
            return False
        avui = avui or date.today()
        try:
            data = datetime.strptime(self.data_limit, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return False
        return data < avui

    def es_urgent(self, avui=None):
        if self.estat != self.ESTAT_PENDENT or not self.data_limit:
            return False
        avui = avui or date.today()
        try:
            data = datetime.strptime(self.data_limit, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return False
        return 0 <= (data - avui).days <= 6

    def __str__(self):
        text = f"[{self.id}] {self.titol} ({self.assignatura}) - estat: {self.estat}"
        if self.data_limit:
            text += f" - data límit: {self.data_limit}"
        if self.es_caducada():
            text += " [CADUCADA]"
        elif self.es_urgent():
            text += " [URGENT]"
        return text

    def __repr__(self):
        return (
            f"Task(id={self.id!r}, titol={self.titol!r}, "
            f"assignatura={self.assignatura!r}, estat={self.estat!r}, "
            f"data_limit={self.data_limit!r})"
        )


Tasca = Task
