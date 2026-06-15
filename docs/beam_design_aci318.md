# Diseño / Revisión de Vigas — ACI 318-25

Motor de cálculo: `revision_vigas_aci_318_25.py`  
Endpoint propuesto: `POST /design/beam/{frame_name}`  
Sistema de unidades interno: **kg · cm · kg/cm²**

---

## 1. Arquitectura de integración

```
ETABS (COM)
    └── Snapshot (SQLite)
            ├── Frame          → nombre de sección asignada
            ├── SectionFrame   → dims JSON  →  bw, h
            ├── Material       → tipo concrete / rebar
            └── ResultFrameForce → M3, V2, T por combo
                                              ↓
                              Mapper ETABS → BeamInput
                                              ↓
                              Motor ACI 318-25 (run_beam_check)
                                              ↓
                              BeamCheckResult (JSON / texto)
```

### Datos auto-llenados desde ETABS

| Campo `BeamInput` | Fuente ETABS DB | Lógica |
|---|---|---|
| `geom.b_w` | `SectionFrame.dims["b"]` | JSON de la sección asignada al frame |
| `geom.h` | `SectionFrame.dims["d"]` | ídem (ETABS llama "d" al peralte total) |
| `geom.span_length_m` | `Joint.x/y/z` nodos I y J | distancia euclidiana entre extremos |
| `demands.Mu_positive_tonm` | `max(ResultFrameForce.M3)` | envolvente sobre todas las estaciones del combo |
| `demands.Mu_negative_tonm` | `abs(min(ResultFrameForce.M3))` | ídem |
| `demands.Vu_ton` | `max(abs(ResultFrameForce.V2))` | máximo absoluto |
| `demands.Tu_tonm` | `max(abs(ResultFrameForce.T))` | máximo absoluto |
| `project.load_combination_name` | query param `load_combo` | |

### Datos que el usuario debe proveer (body JSON)

| Campo | Tipo | Ejemplo | Por qué no viene de ETABS |
|---|---|---|---|
| `fc` | float (kg/cm²) | `280.0` | ETABS guarda E, no f'c |
| `fy` | float (kg/cm²) | `4200.0` | ídem para acero |
| `fyt` | float (kg/cm²) | `4200.0` | ídem para estribos |
| `long_rebar` | objeto | `{bar_size:"#8", qty:3, layers:1}` | decisión de diseño |
| `trans_rebar` | objeto | `{bar_size:"#3", legs:2, spacing_cm:15}` | decisión de diseño |
| `load_combo` | string | `"1.2CM+1.6CV"` | qué combinación envolver |
| `clear_cover` | float (cm) | `4.0` | opcional, default 4 cm |
| `is_seismic` | bool | `false` | clasificación del proyectista |
| `moment_region` | `"positive"\|"negative"` | `"positive"` | punto de revisión |
| `section_type` | `"rectangular"\|"T"\|"L"` | `"rectangular"` | override si ETABS lo omite |

---

## 2. Conversión de unidades ETABS → motor

ETABS almacena resultados en las unidades del modelo (`Snapshot.units`).  
El motor trabaja en **kg y cm** internamente.

| `Snapshot.units` | M3 → ton·m | V2 → ton | T → ton·m |
|---|---|---|---|
| `Ton_m` | ×1 | ×1 | ×1 |
| `KN_m` | ÷9.80665 | ÷9.80665 | ÷9.80665 |
| `Kip_ft` | ×0.13826 | ×0.45359 | ×0.13826 |
| `Kip_in` | ×0.011522 | ×0.45359 | ×0.011522 |

El mapper convierte primero a ton/ton·m y los pasa a `BeamInput.demands` (que el orquestador luego multiplica por 100 000 para pasar a kg·cm).

---

## 3. Resolución de geometría efectiva

Antes de calcular, el orquestador deriva `d` y `d_t` si no se proveen explícitamente:

```
d  = h − cc − dbe − db/2                (1 capa)
d  = h − cc − dbe − db − 2.5/2          (2+ capas, sep vertical = 2.5 cm)
dt = d                                   (capa exterior de tensión)
```

- `cc` = recubrimiento libre (cm)
- `dbe` = diámetro estribo
- `db`  = diámetro barra longitudinal

---

## 4. Flexión — §22.3 / §22.2

### 4.1 Factor β₁ (§22.2.2.4.3)

```
β₁ = 0.85                           si f'c ≤ 280 kg/cm²
β₁ = 0.85 − 0.05·(f'c − 280)/70    si 280 < f'c < 560 kg/cm²
β₁ = 0.65                           si f'c ≥ 560 kg/cm²
```

### 4.2 Bloque rectangular de esfuerzos — sección simplemente reforzada

```
a  = As·fy / (0.85·f'c·b)           profundidad del bloque
c  = a / β₁                         profundidad del eje neutro
εt = 0.003·(dt − c) / c             deformación neta de tensión
```

### 4.3 Factor de reducción φ (§21.2.2)

```
εty = fy / Es                        deformación de fluencia

φ = 0.90    si  εt ≥ εty + 0.003    (controlada por tensión)
φ = 0.65    si  εt ≤ εty            (controlada por compresión)
φ = interpolación lineal             zona de transición
```

### 4.4 Resistencia nominal

```
Mn    = As·fy·(d − a/2)
φMn   = φ·Mn
DCR   = Mu / φMn          ← debe ser ≤ 1.0
```

### 4.5 Acero mínimo (§9.6.1.2)

```
As,min = max(0.80·√f'c / fy, 14 / fy) · bw · d
```

### 4.6 Sección T — momento positivo

Si `a ≤ hf` el patín absorbe todo el bloque → se trata como rectangular de ancho `bf`.  
Si `a > hf`:

```
Asf = 0.85·f'c·(bf − bw)·hf / fy         acero equivalente del patín
Asw = As − Asf                            acero del alma
a   = Asw·fy / (0.85·f'c·bw)

Mn = Asf·fy·(d − hf/2) + Asw·fy·(d − a/2)
```

### 4.7 Sección doblemente reforzada

Si `As_prime > 0`:

```
c_asumida → εs' = 0.003·(c − d')/c
fs'       = min(Es·εs', fy)
Mn        = 0.85·f'c·b·a·(d − a/2) + As'·fs'·(d − d')
```

Si `fs' < fy` se resuelve la ecuadráticra de equilibrio de compatibilidad.

---

## 5. Cortante — §22.5

### 5.1 Parámetros

```
ρw    = As / (bw · d)
λs    = min(√(2 / (1 + d/25)), 1.0)     factor de tamaño (ACI 318-25 §22.5.5.1.3)
```

> ⚠ `λs` es nuevo en ACI 318-25 — reemplaza el factor uniforme de la edición 2019.

### 5.2 Resistencia del concreto Vc

**Ec. moderna** (siempre se calcula):
```
Vc = 2.12 · λs · λ · ρw^(1/3) · √f'c · bw · d
```

**Ec. simplificada** (solo si `Av ≥ Av,min`):
```
Vc = 0.53 · λ · √f'c · bw · d
```

Se usa `Vc = max(moderno, simple)` si hay estribos mínimos; de lo contrario solo la moderna.

### 5.3 Acero mínimo de cortante (§9.6.3.4)

```
Av,min / s = max(0.20·√f'c·bw / fyt ,  3.5·bw / fyt)
```

### 5.4 Resistencia del acero y capacidad total

```
Av / s    = Av_rama · n_ramas / s_prov
Vs        = (Av/s) · fyt · d
φVn       = φ · (Vc + Vs)          φ = 0.75
DCR       = Vu / φVn               ← debe ser ≤ 1.0
```

### 5.5 Límite de sección (§22.5.1.2)

```
Vs,max = 2.12 · √f'c · bw · d     → si Vs > Vs,max: AGRANDAR SECCIÓN
```

### 5.6 Espaciamiento máximo de estribos (§9.7.6.2.2)

```
Si Vs ≤ 1.06·√f'c·bw·d:   s,max = min(d/2, 60 cm)
Si Vs >  1.06·√f'c·bw·d:   s,max = min(d/4, 30 cm)
```

---

## 6. Torsión — §22.7

### 6.1 Umbral de torsión (§22.7.4.1)

```
Acp  = bw · h
pcp  = 2·(bw + h)
Tth  = 0.27 · λ · √f'c · Acp² / pcp
φTth = 0.75 · Tth
```

Si `Tu ≤ φTth` → torsión **despreciable**, no se requiere refuerzo adicional.

### 6.2 Geometría de la sección cerrada

```
x1   = bw − 2·(cc + dbe/2)
y1   = h  − 2·(cc + dbe/2)
Aoh  = x1 · y1                  área encerrada por estribo cerrado
ph   = 2·(x1 + y1)              perímetro del estribo cerrado
Ao   = 0.85 · Aoh               área efectiva de torsión
```

### 6.3 Refuerzo requerido (θ = 45°, cot θ = 1)

```
At/s = Tu / (φ · 2 · Ao · fyt · cot θ)       área por rama / espaciamiento
Al   = (At/s) · ph · (fyt/fy) · cot²θ         acero longitudinal adicional
```

### 6.4 Verificación de interacción V-T (§22.7.7.1)

```
LHS = √[ (Vu/bwd)² + (Tu·ph / 1.7·Aoh²)² ]
RHS = φ · [ Vc/bwd + 2.12·√f'c ]

Condición: LHS ≤ RHS   → si no cumple, agrandar sección
```

---

## 7. Servicio / Flechas — §24.2 / Tabla 9.3.1.1

### 7.1 Peralte mínimo sin cálculo explícito

| Condición de apoyo | h,min |
|---|---|
| Simplemente apoyada | L/16 |
| Continua (extremo libre) | L/18.5 |
| Continua (ambos extremos) | L/21 |
| Voladizo | L/8 |

Si `h ≥ h,min` → **no se requiere cálculo de flechas**.

### 7.2 Si `h < h,min` — momento de fisuración

```
fr   = 2.0 · λ · √f'c           módulo de ruptura
Ig   = bw · h³ / 12              inercia bruta
yt   = h / 2
Mcr  = fr · Ig / yt
```

> El cálculo de `Ie` de Bischoff y la flecha incremental **NO están implementados** en esta versión — se marca como `REQUIERE_VERIFICACION`.

### 7.3 Límite de flecha (Tabla 24.2.2)

| Tipo de elemento | Δ,lim |
|---|---|
| Piso | L/360 |
| Cubierta | L/180 |
| Soporta elementos no dañables | L/240 |
| Soporta elementos dañables | L/480 |

---

## 8. Longitud de desarrollo — §25.4.2

### 8.1 Factores de modificación

| Factor | Condición | Valor |
|---|---|---|
| ψt | Barra superior (> 30 cm de concreto abajo) | 1.3 |
| ψt | Otra posición | 1.0 |
| ψe | Recubierta con epóxico | 1.5 |
| ψe | Sin epóxico | 1.0 |
| ψs | #3 a #6 | 0.8 |
| ψs | #7 en adelante | 1.0 |
| ψg | Gr 60 | 1.0 |
| ψg | Gr 80 | 1.15 |
| ψg | Gr 100 | 1.3 |

### 8.2 Longitud de desarrollo

```
coef = 6.6  (#3–#6)   ó   5.3  (#7–#11)     — ACI 318-25 Tabla 25.4.2.3a

ld  = (fy · ψt · ψe · ψs · ψg) / (coef · λ · √f'c) · db
ld  = max(ld, 30 cm)
```

### 8.3 Empalmes por traslape

```
Clase A:  L_splice = 1.0 · ld
Clase B:  L_splice = 1.3 · ld
```

---

## 9. Detallado — §9.7

| Verificación | Regla |
|---|---|
| Recubrimiento libre | ≥ 4 cm (interior, sin exposición) |
| Separación libre entre barras | ≥ max(db, 2.5 cm) — §25.2.1 |
| Acero de piel | Requerido si h > 90 cm — §9.7.2.3 |
| Ganchos sísmicos 135° | Requeridos en miembros sísmicos — §18.6.4 |
| Estribos cerrados | Requeridos si Tu > φTth — §9.7.5 |

---

## 10. Semáforo de estados

| Estado | Significado |
|---|---|
| `PASS` | Cumple todos los criterios del límite de estado |
| `WARNING` | Cumple numéricamente, pero alguna fórmula requiere verificación contra ACI 318-25 oficial (ej. Vc con λs, ψg) |
| `FAIL` | No cumple: φRn < Ru, sección demasiado pequeña, geometría inválida |
| `NOT_EVALUATED` | Faltan datos de entrada para completar la revisión |

**DCR** (Demand-to-Capacity Ratio) = `Ru / φRn` — valores > 1.0 indican falla.

---

## 11. Resumen de verificaciones marcadas como `REQUIERE_VERIFICACION`

Las siguientes fórmulas están implementadas en la versión de ACI 318-25 del motor pero deben confirmarse contra el texto oficial antes de usar en un proyecto de entrega:

1. **Vc moderno** con `λs` y `ρw^(1/3)` — §22.5.5.1 (nuevo en ACI 318-25)
2. **Factor ψg** en longitud de desarrollo — §25.4.2.4 (grados 80 y 100)
3. **Inercia efectiva Bischoff** `Ie` y flecha incremental — §24.2.3.5
4. **Ganchos estándar** `ℓdh` con `db^1.5` — §25.4.3 (no implementado)
5. **Coeficiente exacto en Tth** — §22.7.4.1 (0.27 vs 0.083√f'c en MPa)

---

## 12. Ejemplo de llamada al endpoint

```http
POST /design/beam/V-101?project=casa_sendero&load_combo=1.2CM+1.6CV
Content-Type: application/json

{
  "fc": 280,
  "fy": 4200,
  "fyt": 4200,
  "clear_cover": 4.0,
  "moment_region": "positive",
  "is_seismic": false,
  "long_rebar": {
    "bar_size": "#8",
    "qty": 3,
    "layers": 1
  },
  "trans_rebar": {
    "bar_size": "#3",
    "legs": 2,
    "spacing_cm": 15,
    "closed_stirrups": false,
    "seismic_hooks": false
  },
  "service": {
    "deflection_limit_type": "floor"
  },
  "development": {
    "bar_location_top": false,
    "epoxy_coated": false,
    "bar_grade": "Gr60",
    "splice_class": "B"
  }
}
```

### Respuesta (resumen)

```json
{
  "frame": "V-101",
  "section": "C30x60",
  "combo": "1.2CM+1.6CV",
  "auto_filled": {
    "bw_cm": 30.0,
    "h_cm": 60.0,
    "span_m": 5.40,
    "Mu_pos_tonm": 12.34,
    "Mu_neg_tonm": 8.90,
    "Vu_ton": 9.21,
    "Tu_tonm": 0.0
  },
  "results": {
    "flexure":        { "status": "PASS",    "DCR": 0.82, "phi_Mn_tonm": 15.05 },
    "shear":          { "status": "WARNING", "DCR": 0.71, "phi_Vn_ton":  13.0  },
    "torsion":        { "status": "PASS",    "is_negligible": true },
    "serviceability": { "status": "PASS",    "h_min_cm": 33.75 },
    "development":    { "status": "WARNING", "ld_cm": 62.4 },
    "detailing":      { "status": "PASS" }
  },
  "overall": "WARNING"
}
```

---

## 13. Fórmulas que ETABS ya calcula (NO duplicar)

ETABS corre el diseño de concreto por su cuenta con `sap.DesignConcrete` (Fase 3 pendiente del API). Esas rutinas son el **diseño automático**; este endpoint hace la **revisión manual con refuerzo definido por el proyectista**, que es el flujo correcto para un memorándum de cálculo con trazabilidad de fórmulas.

---

*Referencia normativa: ACI 318-25 Building Code Requirements for Structural Concrete.*  
*Motor: `revision_vigas_aci_318_25.py` — sistema interno kg·cm.*
