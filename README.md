# EtabsBypassApi

Adaptador REST entre Excel / cualquier UI y ETABS via COM (OAPI).
Los datos se persisten en SQLite — ETABS solo necesita estar abierto al momento del `/sync`.

> **¿Primera vez aquí?** Si no eres programador, empieza por [`GUIA.md`](./GUIA.md) — tiene instalación paso a paso, uso básico y cómo extender el proyecto con ayuda de Claude.

---

## Estructura

```
EtabsBypassApi/
├── main.py                        # Entrypoint: python main.py
├── requirements.txt
├── etabs_data.db                  # SQLite — se crea automáticamente al arrancar
└── app/
    ├── main.py                    # FastAPI app, routers, CORS, startup
    ├── models/
    │   └── tables.py              # Tablas SQLModel (Snapshot + todas las entidades)
    ├── services/
    │   ├── etabs.py               # Conexión COM + lock global
    │   ├── db.py                  # Engine SQLite, sesión, resolve_snapshot_id
    │   └── snapshot.py            # Orquestador del sync completo (batches)
    └── routers/
        ├── status.py              # GET  /status          (live — toca COM)
        ├── sync.py                # POST /sync
        ├── projects.py            # GET  /projects
        ├── stories.py             # GET  /stories
        ├── joints.py              # GET  /joints  /joints/restraints
        ├── frames.py              # GET  /frames  /frames/{name}
        ├── areas.py               # GET  /areas   /areas/{name}
        ├── materials.py           # GET  /materials
        ├── sections.py            # GET  /sections/frames  /sections/areas
        ├── load_patterns.py       # GET  /load-patterns
        ├── load_cases.py          # GET  /load-cases
        ├── load_combos.py         # GET  /load-combos
        └── groups.py              # GET  /groups
```

---

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Swagger UI: `http://127.0.0.1:8000/docs`

---

## Flujo de trabajo

```
1.  Abrir modelo en ETABS
2.  POST /sync          ← lee todo el modelo y lo guarda en SQLite
3.  Cerrar ETABS        ← ya no es necesario
4.  Consultar cualquier GET desde Excel o UI
```

El sync puede tardar varios segundos en modelos grandes (muchos joints/frames).
Si un batch individual falla (método no disponible en tu versión de ETABS),
el sync continúa y el campo del summary mostrará el error específico.

---

## Endpoints

### `POST /sync`

Lee el modelo abierto en ETABS y persiste todo en SQLite.
No recibe body — toma el modelo activo automáticamente.

**Response:**
```json
{
  "snapshot_id": 1,
  "project_name": "EdificioA",
  "synced_at": "2026-05-06T10:30:00+00:00",
  "units": "Ton-m-C",
  "summary": {
    "stories": 8,
    "joints": 342,
    "frames": 180,
    "areas": 95,
    "materials": 4,
    "sections_frame": 12,
    "sections_area": 3,
    "load_patterns": 6,
    "load_cases": 10,
    "load_combos": 8,
    "groups": 2
  }
}
```

Si un batch falla, su valor en `summary` será un string con el error:
```json
{ "load_combos": "error: AttributeError: GetCaseList" }
```

---

### `GET /status`

Único endpoint que toca COM en vivo. Verifica que ETABS esté abierto.

```
GET /status
```

**Response:**
```json
{
  "connected": true,
  "model": {
    "file_path": "C:\\Proyectos\\EdificioA.edb",
    "is_saved": true,
    "units": "Ton-m-C"
  },
  "message": "ETABS conectado"
}
```

---

### `GET /projects`

Lista todos los proyectos sincronizados con su historial de snapshots.

```
GET /projects
GET /projects/EdificioA/snapshots
```

**Response `/projects`:**
```json
[
  {
    "id": 3,
    "project_name": "EdificioA",
    "synced_at": "2026-05-06T10:30:00+00:00",
    "units": "Ton-m-C",
    "model_path": "C:\\Proyectos\\EdificioA.edb"
  }
]
```

---

### Parámetros de consulta — todos los GET de datos

Todos los endpoints de lectura aceptan los mismos dos query params opcionales:

| Param | Tipo | Default | Descripción |
|---|---|---|---|
| `project` | `string` | — | Nombre del proyecto (sin extensión) |
| `snapshot_id` | `int` | — | ID de snapshot específico |

**Prioridad:** `snapshot_id` > `project` > último snapshot global

```
# Último snapshot de cualquier proyecto
GET /frames

# Último snapshot de un proyecto específico
GET /frames?project=EdificioA

# Snapshot exacto
GET /frames?snapshot_id=2

# Combinable con sub-rutas
GET /frames/V1?project=EdificioA
GET /joints/restraints?snapshot_id=3
```

---

### `GET /stories`

```
GET /stories?project=EdificioA
```

```json
[
  { "name": "STORY8", "elevation": 24.0, "height": 3.0, "is_master": true },
  { "name": "STORY7", "elevation": 21.0, "height": 3.0, "is_master": false }
]
```

---

### `GET /joints` · `GET /joints/restraints`

```
GET /joints?project=EdificioA
GET /joints/restraints?project=EdificioA
```

```json
// /joints
[{ "name": "1", "x": 0.0, "y": 0.0, "z": 0.0 }]

// /joints/restraints — solo joints con al menos una restricción activa
[{ "joint_name": "1", "ux": true, "uy": true, "uz": true, "rx": false, "ry": false, "rz": false }]
```

---

### `GET /frames` · `GET /frames/{name}`

```
GET /frames?project=EdificioA
GET /frames/V1?project=EdificioA
```

```json
[{ "name": "V1", "joint_i": "10", "joint_j": "11", "section": "VS-30x60" }]
```

---

### `GET /areas` · `GET /areas/{name}`

```
GET /areas?project=EdificioA
GET /areas/F1?project=EdificioA
```

```json
[{ "name": "F1", "joints": ["10","11","12","13"], "section": "LOSA-12" }]
```

---

### `GET /materials`

```
GET /materials?project=EdificioA
```

```json
[
  { "name": "fc250", "type_name": "Concrete", "E": 22360679.77, "nu": 0.2, "weight": 2.4 },
  { "name": "A36",   "type_name": "Steel",    "E": 200000.0,   "nu": 0.3, "weight": 7.85 }
]
```

---

### `GET /sections/frames` · `GET /sections/areas`

```
GET /sections/frames?project=EdificioA
GET /sections/areas?project=EdificioA
```

```json
// /sections/frames
[
  { "name": "VS-30x60", "material": "fc250", "shape": "Rectangular", "dims": { "d": 0.6, "b": 0.3 } },
  { "name": "IPE-300",  "material": "A36",   "shape": "ISection",    "dims": { "d": 0.3, "bf_top": 0.15, "tf_top": 0.0107, "tw": 0.007 } }
]

// /sections/areas
[{ "name": "LOSA-12", "material": "fc250", "type_name": "Slab", "thickness": 0.12 }]
```

---

### `GET /load-patterns`

```
GET /load-patterns?project=EdificioA
```

```json
[
  { "name": "CM",   "type_name": "Dead",  "self_weight_factor": 1.0 },
  { "name": "CV",   "type_name": "Live",  "self_weight_factor": 0.0 },
  { "name": "SXPOS","type_name": "Quake", "self_weight_factor": 0.0 }
]
```

---

### `GET /load-cases`

```
GET /load-cases?project=EdificioA
```

```json
[
  { "name": "CM",    "type_name": "Linear Static", "type_code": 1 },
  { "name": "MODAL", "type_name": "Modal",          "type_code": 3 }
]
```

---

### `GET /load-combos`

```
GET /load-combos?project=EdificioA
```

```json
[
  {
    "name": "1.4CM",
    "type_name": "Linear Add",
    "cases": [{ "case": "CM", "factor": 1.4 }]
  },
  {
    "name": "1.2CM+1.6CV",
    "type_name": "Linear Add",
    "cases": [
      { "case": "CM", "factor": 1.2 },
      { "case": "CV", "factor": 1.6 }
    ]
  }
]
```

---

### `GET /groups`

```
GET /groups?project=EdificioA
```

```json
[{ "name": "COLUMNAS_N1", "elements": [{ "type": "Frame", "name": "C1" }] }]
```

---

## Consumir desde Excel — Power Query

**Datos → Obtener datos → Desde otras fuentes → Consulta en blanco**

```powerquery
let
    url      = "http://127.0.0.1:8000/frames?project=EdificioA",
    response = Web.Contents(url),
    json     = Json.Document(response),
    tabla    = Table.FromList(json, Splitter.SplitByNothing(), {"Row"}),
    expand   = Table.ExpandRecordColumn(tabla, "Row", {"name","joint_i","joint_j","section"})
in
    expand
```

Cambia `url` y los campos del `ExpandRecordColumn` para cada endpoint.

---

## Consumir desde Excel — VBA (POST /sync)

```vb
Sub SyncEtabs()
    Dim http As Object
    Set http = CreateObject("WinHttp.WinHttpRequest.5.1")
    http.Open "POST", "http://127.0.0.1:8000/sync", False
    http.Send
    MsgBox "Sync completado: " & http.ResponseText
End Sub
```

---

## Cómo agregar un nuevo endpoint

### Si lee de SQLite (patrón estándar)

```python
# app/routers/mi_recurso.py
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import MiTabla   # tabla SQLModel existente

router = APIRouter(prefix="/mi-recurso", tags=["mi-recurso"])

class MiRespuesta(BaseModel):
    name: str
    valor: float

@router.get("", response_model=list[MiRespuesta])
def get_mi_recurso(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(MiTabla).where(MiTabla.snapshot_id == sid)).all()
```

Registrar en `app/main.py`:
```python
from app.routers import mi_recurso
app.include_router(mi_recurso.router)
```

### Si agrega un nuevo batch al sync

1. Agregar la tabla en `app/models/tables.py`
2. Agregar la función `_sync_mi_recurso(sap, session, sid)` en `app/services/snapshot.py`
3. Agregarla al dict `batches` dentro de `run_sync()`

---

## Cómo funciona el acceso a ETABS (OAPI)

### El objeto central: `SapModel`

```python
import comtypes
import comtypes.client

comtypes.CoInitialize()   # obligatorio — COM requiere init por thread
helper = comtypes.client.CreateObject("ETABSv1.Helper")
helper = helper.QueryInterface(comtypes.gen.ETABSv1.cHelper)
etabs  = helper.GetObject("CSI.ETABS.API.ETABSObject")
sap    = etabs.SapModel   # ← punto de entrada a todo
```

### Sub-objetos disponibles en `SapModel`

| Sub-objeto | Qué contiene |
|---|---|
| `sap.Story` | Pisos y elevaciones |
| `sap.PointObj` | Nodos/joints |
| `sap.FrameObj` | Elementos línea (vigas, columnas) |
| `sap.AreaObj` | Elementos área (losas, muros) |
| `sap.PropFrame` | Definiciones de secciones de marcos |
| `sap.PropArea` | Definiciones de secciones de áreas |
| `sap.PropMaterial` | Materiales |
| `sap.LoadPatterns` | Patrones de carga |
| `sap.LoadCases` | Casos de carga (+ sub-objetos por tipo) |
| `sap.RespCombo` | Combinaciones de carga |
| `sap.Groups` | Grupos de selección |
| `sap.GridSys` | Sistemas de ejes/grillas |
| `sap.Results` | Resultados (Fase 2 — requiere análisis) |
| `sap.DesignConcrete` | Diseño de concreto (Fase 3 — requiere diseño) |
| `sap.Analyze` | Control del análisis |

### Patrón de retorno

Casi todos los métodos devuelven una tupla donde el **último elemento es el código de error** (`0` = éxito):

```python
ret = sap.FrameObj.GetNameList()
# ret = (count, ["V1","V2",...], error_code)

if ret[-1] != 0:
    raise Exception("Error ETABS")

count, names = ret[0], ret[1]
```

> **Importante:** algunos métodos documentados en el manual no existen en todas las versiones del COM. Si `comtypes` lanza `AttributeError`, el método no está disponible en tu versión de ETABS. El sync captura estos errores por batch y los reporta en el summary sin abortar.

---

## Registrar como servicio de Windows (NSSM)

```powershell
# Descargar NSSM: https://nssm.cc/download
nssm install EtabsBypassApi "C:\Users\GRADO50\EtabsBypassApi\.venv\Scripts\python.exe" "C:\Users\GRADO50\EtabsBypassApi\main.py"
nssm start EtabsBypassApi
```

---

---

## Fase 2 — Resultados de análisis

> Requiere que el modelo haya sido **corrido** en ETABS antes del `POST /sync`.
> Si el análisis no fue ejecutado, los batches de resultados retornan `0` o se registran como error en el summary — el sync continúa sin abortar.

### Flujo

```
1. Abrir modelo en ETABS
2. Run > Run Analysis  ← el usuario corre el análisis en ETABS
3. POST /sync          ← lee modelo + resultados y guarda todo en SQLite
4. Cerrar ETABS
5. Consultar GET /results/...
```

---

### `GET /results/frames` · `GET /results/frames/{name}`

Fuerzas internas en elementos frame (P, V2, V3, T, M2, M3) por caso de carga y estación.

```
GET /results/frames?project=EdificioA&load_case=CM
GET /results/frames/V1?project=EdificioA&load_case=CM
```

Query params adicionales: `frame_name` (filtro sobre el endpoint raíz), `load_case`.

```json
[
  {
    "frame_name": "V1",
    "load_case": "CM",
    "step_type": "Max",
    "step_num": 1.0,
    "station": 0.0,
    "P": -12.5,
    "V2": 3.2,
    "V3": 0.0,
    "T": 0.0,
    "M2": 0.0,
    "M3": -8.4
  }
]
```

---

### `GET /results/reactions` · `GET /results/reactions/{joint}`

Reacciones en apoyos (solo joints con restricciones activas).

```
GET /results/reactions?project=EdificioA&load_case=1.2CM+1.6CV
GET /results/reactions/1?project=EdificioA
```

```json
[
  {
    "joint_name": "1",
    "load_case": "1.2CM+1.6CV",
    "step_type": "Max",
    "step_num": 1.0,
    "F1": -45.2,
    "F2": 0.0,
    "F3": 120.8,
    "M1": 0.0,
    "M2": 0.0,
    "M3": 0.0
  }
]
```

---

### `GET /results/base-reactions`

Cortante basal total por caso de carga.

```
GET /results/base-reactions?project=EdificioA&load_case=SXPOS
```

```json
[
  {
    "load_case": "SXPOS",
    "step_type": "Max",
    "step_num": 1.0,
    "FX": 248.5,
    "FY": 0.0,
    "FZ": -2340.0,
    "MX": 0.0,
    "MY": 0.0,
    "MZ": 0.0
  }
]
```

---

### `GET /results/modal`

Períodos y frecuencias de todos los modos. Ordenado por número de modo.

```
GET /results/modal?project=EdificioA
```

```json
[
  { "load_case": "MODAL", "mode_num": 1, "period": 0.842, "frequency": 1.188, "circ_freq": 7.464 },
  { "load_case": "MODAL", "mode_num": 2, "period": 0.731, "frequency": 1.368, "circ_freq": 8.594 }
]
```

---

### `GET /results/story-drifts`

Derivas de entrepiso por nivel y dirección.

```
GET /results/story-drifts?project=EdificioA&load_case=SXPOS
GET /results/story-drifts?project=EdificioA&story=STORY3
```

```json
[
  { "story": "STORY3", "load_case": "SXPOS", "step_type": "Max", "step_num": 1.0, "direction": "X", "drift": 0.00312 },
  { "story": "STORY3", "load_case": "SXPOS", "step_type": "Max", "step_num": 1.0, "direction": "Y", "drift": 0.00087 }
]
```

---

## Fase 3 — Diseño estructural

> Requiere que el usuario haya corrido **Design > Run Design** (concreto o acero) en ETABS antes del `POST /sync`.
> Si el diseño no fue ejecutado, los batches retornan `0` y el sync continúa sin abortar.

### Flujo

```
1. Abrir modelo en ETABS
2. Run > Run Analysis
3. Design > Run Design Concrete Frame  (y/o Run Design Steel Frame)
4. POST /sync   ← lee modelo + resultados de análisis + resultados de diseño
5. Cerrar ETABS
6. Consultar GET /design/...
```

El `POST /sync` clasifica automáticamente cada frame por el tipo de material de su sección:
- Material tipo `Concrete` → intenta `GetResultsBeam`, luego `GetResultsColumn`
- Material tipo `Steel`    → `GetResultsFrame`

---

### `GET /design/concrete/beams` · `GET /design/concrete/beams/{name}`

Áreas de acero requeridas por ETABS para vigas de concreto.

```
GET /design/concrete/beams?project=EdificioA
GET /design/concrete/beams/V-101?project=EdificioA
```

Query params adicionales: `frame_name` (filtro sobre el endpoint raíz).

```json
[
  {
    "frame_name": "V-101",
    "station": 0.0,
    "long_bot":   4.52,
    "long_top":   2.85,
    "shear_av_s": 0.0142
  }
]
```

- `long_bot` / `long_top`: área longitudinal inferior/superior requerida (unidades del modelo)
- `shear_av_s`: Av/s requerido (área/longitud) para cortante

---

### `GET /design/concrete/columns` · `GET /design/concrete/columns/{name}`

Áreas de refuerzo requeridas por ETABS para columnas de concreto.

```
GET /design/concrete/columns?project=EdificioA
GET /design/concrete/columns/C-1?project=EdificioA
```

```json
[
  {
    "frame_name": "C-1",
    "station":        0.0,
    "pmm_combo":      "1.2CM+1.6CV",
    "pmm_area":       22.4,
    "v_major_combo":  "1.2CM+1.6CV",
    "av_major":        0.0095,
    "v_minor_combo":  "1.2CM+1.6CV",
    "av_minor":        0.0095,
    "error_summary":   "",
    "warning_summary": ""
  }
]
```

- `pmm_area`: área longitudinal total requerida por interacción P-M-M (unidades del modelo)
- `av_major` / `av_minor`: Av/s por cortante en cada dirección

---

### `GET /design/steel` · `GET /design/steel/{name}`

Relaciones demanda/capacidad (DCR) de ETABS para marcos de acero.

```
GET /design/steel?project=EdificioA
GET /design/steel/MC-1?project=EdificioA
```

```json
[
  {
    "frame_name":    "MC-1",
    "station":        0.0,
    "dcr_total":      0.84,
    "pmm_combo":     "1.2CM+1.0SXPOS",
    "v_major_dcr":    0.41,
    "v_major_combo": "1.2CM+1.6CV",
    "v_minor_dcr":    0.12,
    "v_minor_combo": "1.2CM+1.6CV",
    "error_summary":  "",
    "warning_summary": ""
  }
]
```

- `dcr_total`: DCR gobernante (MyDCRatio) — combinación de todos los estados límite
- Frames con `dcr_total > 1.0` no cumplen diseño

---

## Notas

- La API solo acepta conexiones de `localhost` — no exponerla en red sin agregar autenticación
- ETABS COM no es thread-safe: todos los accesos COM usan `etabs_lock` (threading.Lock global)
- COM requiere `comtypes.CoInitialize()` por thread — ya está en `get_sap_model()`
- `GET /status` siempre toca COM en vivo; el resto lee de SQLite (`etabs_data.db`)
