# SPECIFICATIONS.md — Sistema Tasks_app (v2.0)

## Increment 1 — Creació i llistat de tasques

## 1. Visió General
Tasks_app és una eina CLI lleugera per ajudar als estudiants a gestionar les seves tasques acadèmiques diàries.

## 2. User Stories (Històries d'Usuari)
- US-01: Com a estudiant, vull afegir una tasca amb títol i assignatura per recordar els meus deures.
- US-02: Com a estudiant, vull veure la llista de tasques pendents per organitzar el meu temps.

## 3. Model de Dades (Mermaid)
```mermaid
classDiagram
    class Tasca {
        +int id
        +string títol
        +string assignatura
        +string estat
    }
```

## 4. Requisits
- RF-01 : El sistema tasks_app ha de guardar les tasques en un fitxer JSON de persistència local.
- RF-02 : Si el fitxer `data/tasks.json` no existeix, el sistema tasks_app ha de crear `data/tasks.json`  inicialitzat amb una llista JSON buida ([])
- RF-03 : El sistema tasks_app ha de proveir a l'estudiant la capacitat de crear una nova tasca amb estat 'pendent' mitjançant el comandament add --title <títol> --subject <assignatura>.
- RF-04: El sistema tasks_app ha de proveir a l’estudiant la capacitat de visualitzar totes les tasques registrades (incloent-hi el seu ID, títol, assignatura i estat) mitjançant el comandament list.

## 5. Criteris d’acceptació i proves (Gherkin scenarios)
- GS-01: Creació correcta d'una tasca
  Atès que la base de dades JSON no conté encara tasques
  quan l’estudiant executa `python src/tasks_app.py add --title 'Pràctica 1' --subject 'RS'`
  aleshores el sistema confirma `Tasca [ID: 1] creada amb èxit`
  i la tasca queda registrada al fitxer `data/tasks.json`.

- GS-02: Llistat de tasques quan `data/tasks.json` no conté registres 
  Atès que la base de dades JSON no conté encara tasques
  quan l’estudiant executa `python src/tasks_app.py list`
  aleshores el sistema mostra `Registre de tasques buit.` 

- GS-03: Llistat de tasques quan data/tasks.json conté registres
  Atès que el fitxer `data/tasks.json` conté les següents tasques:
    | id | títol          | assignatura | estat   |
    | 1  | Pràctica 1     | RS          | pendent |
    | 2  | Examen parcial | SO          | pendent |
  quan l’estudiant executa `python src/tasks_app.py list`
  aleshores el sistema mostra per pantalla:
    "[1] Pràctica 1 (RS) - estat: pendent"
    "[2] Examen parcial (SO) - estat: pendent"

---

## Increment 2 — Gestió de tasques

### 6. User Stories
- US-03: Com a estudiant, vull assignar una data límit a una tasca per planificar els lliuraments.
- US-04: Com a estudiant, vull modificar una tasca per corregir errors en les seves dades.
- US-05: Com a estudiant, vull marcar una tasca com a completada per controlar el meu progrés.
- US-06: Com a estudiant, vull identificar les tasques caducades per detectar retards.
- US-07: Com a estudiant, vull identificar les tasques urgents per prioritzar els lliuraments.

### 7. Model de Dades
S'afegeix l'atribut opcional `data_limit` (string, format YYYY-MM-DD) al model Tasca. L'ID identifica la tasca i no es modifica.

### 8. Requisits
- RF-05: El sistema tasks_app ha de proveir a l'estudiant la capacitat d'assignar una data límit mitjançant el paràmetre `--due YYYY-MM-DD` del comandament `add` i mostrar-la en executar `list`.
- RF-06: El sistema tasks_app ha de proveir a l'estudiant la capacitat de modificar el títol, l'assignatura, l'estat i la data límit d'una tasca mitjançant `edit --id <ID>` i els paràmetres `--title`, `--subject`, `--status` i `--due`, conservant els atributs no indicats.
- RF-07: El sistema tasks_app ha de proveir a l'estudiant la capacitat de marcar una tasca com a completada mitjançant `complete --id <ID>`.
- RF-08: Si una tasca pendent té una data límit anterior a la data actual, el sistema tasks_app ha de mostrar `[CADUCADA]` en llistar-la.
- RF-09: Si una tasca pendent té una data límit entre avui i els sis dies següents, el sistema tasks_app ha de mostrar `[URGENT]` en llistar-la. Les tasques completades o sense data límit no han de mostrar cap dels dos indicadors.
- RF-10: Si la data indicada no és vàlida, l'estat no és pendent o completada, o l'ID indicat no existeix, el sistema tasks_app ha de mostrar un error i no ha de modificar el registre.
- RF-11: El sistema tasks_app ha de conservar els canvis al fitxer JSON local i permetre consultar les tasques de l'Increment 1 sense data límit.

### 9. Criteris d'acceptació i proves (Gherkin scenarios)
- GS-04 (RF-05): Creació amb data límit
  - Atès que el registre està buit,
  - quan l'estudiant executa `add --title "Pràctica 2" --subject RS --due 2027-01-15`,
  - aleshores es desa la tasca pendent amb la data indicada i aquesta es mostra amb `list`.

- GS-05 (RF-06, RF-11): Modificació d'una tasca
  - Atès que existeix una tasca pendent amb ID 1,
  - quan l'estudiant executa `edit --id 1 --title "Examen" --subject SO --due 2027-01-20 --status pendent`,
  - aleshores es desen els atributs indicats i es conserva l'ID. Si només indica un atribut, la resta es conserva.

- GS-06 (RF-07, RF-11): Compleció d'una tasca
  - Atès que existeix una tasca pendent amb ID 1,
  - quan l'estudiant executa `complete --id 1`,
  - aleshores el seu estat passa a completada i es desa al JSON.

- GS-07 (RF-08): Tasca caducada
  - Atès que avui és 2026-12-10 i una tasca pendent té data límit 2026-12-09,
  - quan l'estudiant executa `list`,
  - aleshores la tasca apareix amb `[CADUCADA]` i sense `[URGENT]`.

- GS-08 (RF-09): Tasques urgents
  - Atès que avui és 2026-12-10 i hi ha tasques pendents amb dates límit 2026-12-10, 2026-12-16 i 2026-12-17,
  - quan l'estudiant executa `list`,
  - aleshores només les dues primeres mostren `[URGENT]`.

- GS-09 (RF-10): Dades incorrectes
  - Atès que existeix una tasca amb ID 1 i no existeix l'ID 99,
  - quan l'estudiant intenta crear o editar una tasca amb data 2027-02-30, editar amb un estat invàlid o editar o completar l'ID 99,
  - aleshores cada operació mostra un error i el registre es manté intacte.

- GS-10 (RF-09, RF-11): Tasques sense indicadors
  - Atès que avui és 2026-12-10 i hi ha una tasca completada amb data límit 2026-12-09 i una tasca antiga sense data límit,
  - quan l'estudiant executa `list`,
  - aleshores es mostren les dues tasques sense cap indicador. 

---

## Increment 3 — Consultes i filtres de tasques

### User Stories

- US-08: Com a estudiant, vull consultar un resum de les meves tasques per conèixer el meu progrés acadèmic.
- US-09: Com a estudiant, vull filtrar les tasques per assignatura per organitzar millor la feina.
- US-10: Com a estudiant, vull cercar tasques per paraula clau del títol per trobar-les fàcilment.

### Requisits funcionals

- RF-12: El sistema tasks_app ha de proveir a l'estudiant la capacitat de consultar el nombre total de tasques, pendents, completades, caducades i urgents mitjançant el comandament `list --summary`.
- RF-13: El sistema tasks_app ha de proveir a l'estudiant la capacitat de llistar les tasques d'una assignatura mitjançant el comandament `list --subject <assignatura>`.
- RF-14: El sistema tasks_app ha de proveir a l'estudiant la capacitat de llistar les tasques que contenen una paraula clau al títol mitjançant el comandament `list --keyword <paraula>`.
- RF-15: Si cap tasca compleix el filtre indicat, el sistema tasks_app ha de mostrar un missatge informatiu.
- RF-16: El sistema tasks_app ha de realitzar les cerques sense distingir entre majúscules i minúscules.

### Criteris d'acceptació i proves (Gherkin scenarios)

- GS-11: Resum de tasques
  Atès que el registre conté cinc tasques, tres pendents i dues completades,
  i que una de les pendents està caducada i una altra és urgent,
  quan l'estudiant executa `list --summary`,
  aleshores el sistema mostra:
  - Total: 5
  - Pendents: 3
  - Completades: 2
  - Caducades: 1
  - Urgents: 1

- GS-12: Filtratge per assignatura
  Atès que existeixen dues tasques de RS i una de SO,
  quan l'estudiant executa `list --subject RS`,
  aleshores el sistema mostra únicament les dues tasques de RS.

- GS-13: Cerca per paraula clau
  Atès que existeixen les tasques "Examen parcial" i "Pràctica 1",
  quan l'estudiant executa `list --keyword examen`,
  aleshores el sistema mostra únicament la tasca "Examen parcial".

- GS-14: Filtre sense resultats
  Atès que no existeix cap tasca de l'assignatura BD,
  quan l'estudiant executa `list --subject BD`,
  aleshores el sistema mostra un missatge indicant que no s'han trobat tasques.
