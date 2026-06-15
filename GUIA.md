# Guía de inicio — EtabsBypassApi

> Esta guía está escrita para alguien que **no programa** pero quiere usar y adaptar esta herramienta con ayuda de Claude (IA). No necesitas entender el código para seguir estos pasos.

---

## ¿Qué hace esto?

ETABS es un software de análisis estructural. El problema es que sus datos solo son accesibles mientras ETABS está abierto, y solo desde adentro del programa.

**EtabsBypassApi resuelve eso:** es un pequeño servidor que se ejecuta en tu computadora y actúa como puente. El flujo es simple:

```
1. Abres tu modelo en ETABS
2. Le dices al servidor "sincroniza" → extrae todo el modelo y lo guarda en una base de datos local
3. Cierras ETABS
4. Ahora puedes consultar todos los datos (vigas, columnas, cargas, resultados, diseño)
   desde Excel, un navegador, o cualquier otra aplicación — sin necesitar ETABS abierto
```

Es como hacer una "fotografía" completa de tu modelo ETABS que puedes consultar después.

---

## Requisitos antes de instalar

Necesitas tener instalado en tu computadora:

1. **ETABS** — debe estar instalado (no necesita estar abierto para consultar datos, pero sí para la sincronización inicial)
2. **Python 3.11 o superior** — [descargar aquí](https://www.python.org/downloads/)
   - Durante la instalación, marca la casilla **"Add Python to PATH"**
3. **Git** (opcional, para descargar el proyecto) — [descargar aquí](https://git-scm.com/download/win)

Para verificar que Python quedó instalado, abre la terminal (busca "PowerShell" en el menú inicio) y escribe:

```
python --version
```

Debe mostrar algo como `Python 3.12.x`. Si dice "no se reconoce el comando", Python no quedó en el PATH — vuelve a instalarlo marcando esa casilla.

---

## Instalación

### Paso 1 — Descargar el proyecto

Si tienes Git instalado, abre PowerShell y ejecuta:

```powershell
git clone https://github.com/grado50/EtabsBypassApi.git
cd EtabsBypassApi
```

Si no tienes Git, descarga el proyecto como ZIP desde GitHub (botón verde "Code" → "Download ZIP") y descomprímelo en una carpeta de tu elección.

---

### Paso 2 — Crear el entorno virtual

En PowerShell, dentro de la carpeta del proyecto:

```powershell
python -m venv .venv
```

Esto crea una carpeta `.venv` con una instalación de Python aislada. Solo necesitas hacerlo una vez.

---

### Paso 3 — Instalar dependencias

```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

Verás que descarga varias librerías. Cuando termine, el cursor regresa sin error.

---

### Paso 4 — Iniciar el servidor

```powershell
python main.py
```

Deberías ver algo como:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

El servidor está corriendo. Déjalo abierto mientras lo uses. Para detenerlo, presiona `Ctrl + C`.

---

## Uso básico

### Abrir el panel de control

Con el servidor corriendo, abre tu navegador y entra a:

```
http://127.0.0.1:8000/docs
```

Verás una interfaz llamada **Swagger UI** — es un panel interactivo donde puedes ver todos los datos disponibles y hacer consultas directamente desde el navegador, sin necesitar programar nada.

---

### Sincronizar un modelo de ETABS

Este es el paso más importante: extraer los datos de tu modelo.

1. **Abre tu modelo en ETABS** y espera a que cargue completamente
2. Ve al panel en el navegador (`http://127.0.0.1:8000/docs`)
3. Busca la sección **sync** → haz clic en `POST /sync` → clic en "Try it out" → clic en "Execute"
4. Espera unos segundos (modelos grandes pueden tardar más)
5. Verás una respuesta JSON con un resumen: cuántas vigas, columnas, cargas, etc. se leyeron

Listo. A partir de ahora puedes cerrar ETABS y seguir consultando los datos.

---

### Consultar datos

En el mismo panel (`/docs`), cada sección corresponde a un tipo de dato:

| Sección | Qué contiene |
|---------|-------------|
| `projects` | Lista de modelos sincronizados |
| `stories` | Pisos del edificio y sus elevaciones |
| `frames` | Vigas y columnas (elementos lineales) |
| `areas` | Losas y muros (elementos de área) |
| `materials` | Materiales definidos (concreto, acero, etc.) |
| `sections` | Secciones transversales de elementos |
| `load-patterns` | Patrones de carga (CM, CV, sismo, etc.) |
| `load-cases` | Casos de carga |
| `load-combos` | Combinaciones de carga |
| `results` | Fuerzas internas, reacciones, derivas (requiere análisis previo) |
| `design` | Áreas de acero requeridas, DCR (requiere diseño previo) |

Para cada endpoint, haz clic → "Try it out" → agrega el nombre del proyecto si quieres filtrar → "Execute".

---

### Consultar desde Excel

Si prefieres trabajar en Excel, puedes conectarlo directamente a los datos:

1. En Excel: **Datos → Obtener datos → Desde otras fuentes → Consulta en blanco**
2. En el editor que se abre, escribe:

```
= Json.Document(Web.Contents("http://127.0.0.1:8000/frames?project=NombreDeTuProyecto"))
```

Cambia `frames` por el tipo de dato que necesitas, y `NombreDeTuProyecto` por el nombre real de tu modelo (sin extensión `.edb`).

---

## Si necesitas que el servidor arranque solo (sin abrir PowerShell cada vez)

Puedes registrarlo como servicio de Windows. Descarga [NSSM](https://nssm.cc/download), y en PowerShell como administrador:

```powershell
nssm install EtabsBypassApi "C:\ruta\a\EtabsBypassApi\.venv\Scripts\python.exe" "C:\ruta\a\EtabsBypassApi\main.py"
nssm start EtabsBypassApi
```

Cambia las rutas por donde instalaste el proyecto. Después de esto, el servidor arranca automáticamente con Windows y siempre estará disponible en `http://127.0.0.1:8000`.

---

## Cómo extender el proyecto con ayuda de Claude

Este proyecto fue diseñado para poder adaptarse. Si necesitas que extraiga nuevos datos de ETABS, que agregue nuevos endpoints, o que cambie el comportamiento de alguna consulta, **Claude puede ayudarte a hacerlo aunque no programes**.

### Cómo pedirle ayuda a Claude

Lo más importante es darle contexto. Cuando abras una conversación con Claude (en claude.ai o Claude Code), compártele estos archivos del proyecto para que entienda cómo funciona:

- `README.md` — documentación técnica completa
- `app/models/tables.py` — estructura de la base de datos
- `app/services/snapshot.py` — cómo se extraen los datos de ETABS
- El archivo del router que quieras modificar (ej: `app/routers/frames.py`)

Puedes arrastrar los archivos directamente a la ventana de chat de Claude.

---

### Ejemplos de cosas que puedes pedirle a Claude

**Para consultar datos nuevos que ya están en la base de datos:**
> "Necesito un endpoint que me dé solo las vigas del piso 3. Aquí están los archivos del proyecto. ¿Cómo lo agrego?"

**Para extraer datos nuevos de ETABS:**
> "Quiero que el sync también guarde las propiedades de las líneas de grilla. Tengo estos archivos. ¿Qué necesito cambiar?"

**Para entender qué hace el código:**
> "Explícame con palabras simples qué hace el archivo snapshot.py. No necesito todos los detalles técnicos, solo entender el flujo."

**Para conectar con Excel de una forma específica:**
> "Quiero que Excel me muestre las derivas de todos los pisos en una tabla automática que se actualice. ¿Cómo lo hago con Power Query?"

---

### Qué esperar de Claude

Claude puede escribir el código que necesitas, explicarte qué hace cada parte, y decirte exactamente en qué archivos pegar los cambios. No necesitas entender el código, solo seguir las instrucciones que te da y copiar/pegar donde te indica.

Si algo no funciona, compártele el mensaje de error que ves en la terminal y te ayudará a corregirlo.

---

## Solución de problemas frecuentes

| Problema | Qué hacer |
|----------|-----------|
| `python: command not found` | Reinstala Python marcando "Add to PATH" |
| El servidor no arranca | Verifica que estás dentro de la carpeta del proyecto y con el entorno virtual activado (`.venv\Scripts\activate`) |
| `POST /sync` retorna error de conexión | Verifica que ETABS esté abierto con un modelo cargado |
| Los datos que esperaba no aparecen | Verifica en el `summary` del sync si ese batch tuvo un error (aparece como texto en lugar de número) |
| Excel no conecta | Verifica que el servidor esté corriendo (`http://127.0.0.1:8000/docs` debe abrir en el navegador) |

Si el problema no está en esta tabla, copia el mensaje de error completo y consúltale a Claude — con el mensaje exacto puede darte la solución.

---

## Glosario rápido

| Término | Significado simple |
|---------|-------------------|
| **Servidor / API** | Un programa que corre en tu computadora y responde preguntas sobre los datos |
| **Endpoint** | Una URL específica que entrega un tipo de dato (ej: `/frames` entrega vigas) |
| **Sync** | El proceso de leer el modelo ETABS y guardar todo en la base de datos local |
| **Snapshot** | Una "fotografía" del modelo en un momento dado; cada sync crea uno |
| **SQLite** | La base de datos local donde se guardan los datos (es un archivo `.db` en la carpeta) |
| **JSON** | El formato en que se entregan los datos (parecido a una lista estructurada) |
| **DCR** | Demand-to-Capacity Ratio — qué tan cargado está un elemento respecto a su capacidad máxima. DCR > 1.0 significa que no cumple |
