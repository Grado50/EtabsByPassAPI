# Diseño de Vigas de Concreto — El Proceso Real

> Para un desarrollador que no es ingeniero civil.
> Objetivo: entender qué cálculos existen, en qué orden se ejecutan, y por qué.

---

## La idea central (el modelo mental)

Una viga es una barra horizontal que recibe cargas verticales y las transfiere a sus apoyos.

El concreto es fuerte para **comprimir** y frágil para **jalar** (tensión).  
El acero es fuerte para ambas cosas, pero caro — por eso se pone solo donde el concreto falla.

```
Carga ↓↓↓↓↓↓↓↓↓↓↓

   ─────────────────────  ← zona superior: COMPRESIÓN (concreto trabaja bien)
   ─────────────────────
   ─ ● ● ● ● ● ● ● ● ─  ← zona inferior: TENSIÓN (el acero toma esto)

   ▲                   ▲
 Apoyo               Apoyo
```

El **diseño** consiste en responder tres preguntas:
1. ¿Cuánto acero horizontal pongo para resistir el doblamiento? → **Flexión**
2. ¿Cuántos aros (estribos) pongo para que no se parta verticalmente? → **Cortante**
3. ¿Cuánto acero extra pongo si la viga se tuerce? → **Torsión**

Todo lo demás (servicio, desarrollo, detallado) son verificaciones adicionales de que la solución es práctica y segura a largo plazo.

---

## Los datos que entran

Antes de calcular nada, necesitas dos grupos de datos:

### Grupo A — Lo que ETABS da (resultado del análisis)
Estas son las **fuerzas reales** que actúa sobre la viga bajo las cargas de diseño:

| Variable | Qué es | Unidades típicas |
|---|---|---|
| `Mu` | Momento flector (qué tanto quiere doblarse) | ton·m |
| `Vu` | Fuerza cortante (qué tanto quiere partirse) | ton |
| `Tu` | Torsión (qué tanto quiere girarse sobre su eje) | ton·m |

> Piensa en `Mu` como el torque que dobla la viga, `Vu` como la fuerza que la corta en dos, y `Tu` como si alguien intentara retorcerla.

### Grupo B — Lo que el proyectista decide
Estas son las **propiedades físicas** de la viga y el acero que propone usar:

| Variable | Qué es | Ejemplo |
|---|---|---|
| `bw` | Ancho de la viga | 30 cm |
| `h` | Peralte total (altura) | 60 cm |
| `fc` | Resistencia del concreto | 280 kg/cm² |
| `fy` | Resistencia del acero longitudinal | 4200 kg/cm² |
| `fyt` | Resistencia del acero de estribos | 4200 kg/cm² |
| `cc` | Recubrimiento libre (espacio entre estribo y borde) | 4 cm |
| `As` | Área de acero longitudinal propuesta (barras en tensión) | 3 barras #8 = 15.21 cm² |
| `Av/s` | Área de estribo por unidad de longitud | 2 ramas #3 / 15 cm = 0.0947 cm²/cm |

---

## Cadena de cálculo — vista general

```
ETABS  ──→  Mu, Vu, Tu
Proyectista ──→  bw, h, fc, fy, As, Av/s

         ↓
┌──────────────────────────────┐
│  PASO 0: Geometría efectiva  │  derivar d y dt desde h, cc, barras
└──────────────────────────────┘
         ↓
┌──────────────────────────────┐
│  PASO 1: FLEXIÓN             │  ¿aguanta el doblamiento?
└──────────────────────────────┘
         ↓
┌──────────────────────────────┐
│  PASO 2: CORTANTE            │  ¿aguanta el corte vertical?
└──────────────────────────────┘
         ↓
┌──────────────────────────────┐
│  PASO 3: TORSIÓN             │  ¿aguanta el giro?  (si Tu > 0)
└──────────────────────────────┘
         ↓
┌──────────────────────────────┐
│  PASO 4: SERVICIO            │  ¿se va a flechar demasiado?
└──────────────────────────────┘
         ↓
┌──────────────────────────────┐
│  PASO 5: DESARROLLO          │  ¿las barras son suficientemente largas?
└──────────────────────────────┘
         ↓
┌──────────────────────────────┐
│  PASO 6: DETALLADO           │  ¿caben las barras físicamente?
└──────────────────────────────┘
         ↓
      DCR, STATUS
```

Cada paso produce un **DCR** (Demand-to-Capacity Ratio = demanda / capacidad).  
- DCR < 1.0 → cumple  
- DCR ≥ 1.0 → no cumple

---

## PASO 0 — Geometría efectiva

El `h` es la altura total. El acero no está en el borde — está un poco adentro.  
La distancia desde el borde **inferior** al **centroide del acero** se llama `d` (peralte efectivo).

```
h ┌─────────────────┐
  │                 │
  │  cc + dbe + db/2│  ← distancia al centro del acero
  │                 │
  │  ● ● ● ● ● ●   │  ← centroide del acero de tensión
  └─────────────────┘

d = h − cc − dbe − db/2       (una capa de barras)
d = h − cc − dbe − db − 1.25  (dos capas, separadas 2.5 cm)
```

Donde:
- `dbe` = diámetro del estribo
- `db` = diámetro de la barra longitudinal

`dt` = distancia a la barra más alejada del eje neutro (si hay una sola capa, `dt = d`).

---

## PASO 1 — Flexión

### Pregunta: ¿el acero propuesto puede resistir el momento Mu?

#### 1.1 Bloque de compresiones (modelo simplificado)

El concreto en compresión se idealiza como un bloque rectangular de profundidad `a`:

```
a = (As · fy) / (0.85 · fc · bw)
```

- `As · fy` = fuerza total del acero jalando hacia abajo
- `0.85 · fc · bw` = intensidad del bloque de compresión por unidad de longitud

```
   ─────────────  ← borde superior
   ████████████  ← bloque de compresión de altura `a`
   ─────────────  ← eje neutro (profundidad c = a / β1)
   .............
   ─────────────
   ● ● ● ● ● ●  ← acero en tensión
   ─────────────
```

#### 1.2 Profundidad del eje neutro y deformación del acero

```
c = a / β1

β1 = 0.85                             si fc ≤ 280 kg/cm²
β1 = 0.85 − 0.05·(fc − 280)/70       si 280 < fc < 560
β1 = 0.65                             si fc ≥ 560
```

La deformación unitaria del acero más alejado:

```
εt = 0.003 · (dt − c) / c
```

> El 0.003 es la deformación máxima del concreto en compresión (norma ACI).  
> Si εt es grande, el acero se jala mucho antes de que el concreto falle → viga dúctil → bueno.

#### 1.3 Factor de reducción φ

Penaliza la resistencia teórica según qué tan dúctil es la sección:

```
εty = fy / Es      ← deformación de fluencia del acero (Es = 2,040,000 kg/cm²)

φ = 0.90    si εt ≥ εty + 0.003    (sección controlada por tensión → más dúctil → menos penalización)
φ = 0.65    si εt ≤ εty            (sección controlada por compresión → peligrosa)
φ = interpolación lineal entre 0.65 y 0.90 en la zona de transición
```

#### 1.4 Momento resistente

```
Mn    = As · fy · (d − a/2)       ← par de fuerzas internas
φMn   = φ · Mn                    ← momento resistente reducido
DCR   = Mu / φMn                  ← debe ser ≤ 1.0
```

> La fórmula `d − a/2` es el brazo de palanca: la distancia entre el centro del bloque de compresión y el acero en tensión. Cuanto mayor sea, más momento puede resistir con el mismo acero.

#### 1.5 Acero mínimo

El código exige un acero mínimo para evitar falla frágil repentina:

```
As,min = max(0.80·√fc / fy,  14 / fy) · bw · d
```

Si `As_provisto < As,min` → falla aunque el DCR de flexión sea < 1.

---

## PASO 2 — Cortante

### Pregunta: ¿los estribos son suficientes para evitar que la viga se rompa diagonalmente?

El concreto por sí solo resiste parte del cortante. El resto lo toman los estribos.

```
φVn = φ · (Vc + Vs) ≥ Vu

donde φ = 0.75
```

#### 2.1 Lo que aporta el concreto (Vc)

ACI 318-25 usa una fórmula moderna que depende de la cuantía de acero longitudinal (`ρw`) y del tamaño de la sección (`λs`):

```
ρw = As / (bw · d)                        ← cuantía longitudinal

λs = √(2 / (1 + d/25)) ≤ 1.0             ← factor de tamaño:
                                             vigas grandes se vuelven
                                             proporcionalmente más débiles

Vc = 2.12 · λs · λ · ρw^(1/3) · √fc · bw · d
```

> `λ = 1.0` para concreto normal, `< 1.0` para concreto liviano.  
> El `ρw^(1/3)` captura que más acero longitudinal = más resistencia diagonal (las barras cosen las grietas).

Si el Av provisto es mayor al mínimo, también se puede usar la fórmula más simple:
```
Vc = 0.53 · λ · √fc · bw · d       (solo si Av ≥ Av,min)
```
Se usa el mayor de los dos.

#### 2.2 Lo que aportan los estribos (Vs)

```
Av/s = (Av_por_rama · número_de_ramas) / espaciamiento

Vs   = (Av/s) · fyt · d
```

#### 2.3 Acero mínimo de cortante

```
Av,min/s = max(0.20·√fc · bw/fyt ,  3.5 · bw/fyt)
```

#### 2.4 Límite de sección — si la sección es demasiado pequeña

```
Vs,max = 2.12 · √fc · bw · d

Si Vs > Vs,max → la sección no puede funcionar aunque pongas infinitos estribos → AGRANDAR
```

#### 2.5 Espaciamiento máximo de estribos

Los estribos no pueden estar demasiado separados porque las grietas diagonales son inclinadas:

```
Si Vs ≤ 1.06·√fc·bw·d:   s,max = min(d/2, 60 cm)
Si Vs >  1.06·√fc·bw·d:   s,max = min(d/4, 30 cm)
```

---

## PASO 3 — Torsión

### Pregunta: ¿la viga se tuerce? Si sí, ¿cuánto acero extra necesita?

Primero se calcula si la torsión es suficientemente grande para que importe:

```
Acp = bw · h                          ← área de la sección bruta
pcp = 2·(bw + h)                      ← perímetro de la sección bruta

Tth = 0.27 · λ · √fc · Acp² / pcp    ← umbral de torsión

Si Tu ≤ 0.75 · Tth  →  torsión despreciable, no se necesita refuerzo extra
```

Si `Tu` es mayor al umbral, hay que agregar:

**Estribos cerrados** (la torsión requiere que el estribo cierre completamente alrededor de la sección):

```
Aoh = área encerrada por el estribo cerrado
Ao  = 0.85 · Aoh

At/s = Tu / (0.75 · 2 · Ao · fyt)   ← área de estribo torsión por unidad de longitud
```

**Acero longitudinal adicional** (la torsión también jala las barras en sentido diagonal):

```
Al = (At/s) · perímetro_estribo · (fyt/fy)
```

**Interacción Cortante + Torsión** (ambos atacan el mismo estribo):

```
√[ (Vu/bwd)² + (Tu·ph/1.7·Aoh²)² ]  ≤  0.75·[Vc/bwd + 2.12·√fc]
```

Si no cumple → la sección es demasiado pequeña para las dos fuerzas combinadas.

---

## PASO 4 — Servicio (Flechas)

### Pregunta: ¿la viga se va a flechar demasiado con las cargas normales (sin factorizar)?

Las normas primero verifican si la altura de la viga es suficiente sin calcular explícitamente la flecha:

```
h,min = L / factor

Condición de apoyo        Factor
─────────────────────────────────
Simplemente apoyada         16
Continua (extremo libre)    18.5
Continua (ambos extremos)   21
Voladizo                     8
```

Si `h ≥ h,min` → no se necesita calcular la flecha, la sección es suficientemente rígida.

Si `h < h,min` → hay que calcular la flecha real y compararla con:

```
Δ,lim = L / 360    (pisos con particiones)
Δ,lim = L / 480    (pisos que soportan elementos frágiles)
```

---

## PASO 5 — Longitud de desarrollo

### Pregunta: ¿qué tan largo debe ser el anclaje del acero para que no se deslice?

Las barras transfieren su fuerza al concreto por adherencia a lo largo de su longitud. Si son muy cortas, se arrancan.

```
ld = (fy · ψt · ψe · ψs · ψg) / (coef · λ · √fc) · db

donde:
  db   = diámetro de la barra
  ψt   = 1.3 si la barra está arriba y hay > 30 cm de concreto fresco abajo
         (el concreto sube y deja microvacíos debajo de la barra)
  ψe   = 1.5 si la barra tiene recubrimiento epóxico (menos adherencia)
  ψs   = 0.8 para barras pequeñas (#3 a #6)
  ψg   = 1.0 (Grado 60) / 1.15 (Grado 80) / 1.30 (Grado 100)
  coef = 6.6 (#3–#6) / 5.3 (#7–#11)

ld ≥ 30 cm siempre
```

**Empalmes por traslape** (cuando dos barras se juntan):
```
L_empalme = 1.0 · ld   (Clase A, ≤ 50% de las barras empalmadas en la misma zona)
L_empalme = 1.3 · ld   (Clase B, > 50% empalmadas)
```

---

## PASO 6 — Detallado

Verificaciones físicas y constructivas:

| Verificación | Regla |
|---|---|
| Recubrimiento libre | ≥ 4 cm (ambientes interiores normales) |
| Separación libre entre barras | ≥ max(diámetro barra, 2.5 cm) — para que el concreto pueda pasar entre ellas |
| Acero de piel | Si h > 90 cm, poner barras en el alma de la viga para controlar fisuras |
| Ganchos sísmicos | Si la estructura es sísmica, los estribos deben cerrar a 135° (no a 90°) |
| Estribos cerrados | Obligatorio si hay torsión significativa |

---

## El DCR — el número que lo resume todo

Cada verificación produce un número:

```
DCR = Demanda / Capacidad
    = Lo que pide ETABS / Lo que resiste la sección propuesta
```

| DCR | Significado |
|---|---|
| < 0.80 | Holgado — quizás la sección está sobrediseñada |
| 0.80 – 1.00 | Eficiente |
| = 1.00 | Exactamente en el límite |
| > 1.00 | **FALLA** — la sección no resiste |

---

## Resumen de la cadena completa como funciones

```python
# Entradas desde ETABS
Mu, Vu, Tu = etabs.get_demands(frame, combo)

# Entradas del proyectista
bw, h, fc, fy, fyt, cc, As, Av_per_s, s = diseñador.input()

# Paso 0: geometría
d, dt = calc_d(h, cc, dbe, db, capas)

# Paso 1: flexión
beta1        = calc_beta1(fc)
a            = calc_bloque(As, fy, fc, bw)
c            = a / beta1
eps_t        = calc_deformacion(dt, c)
phi          = calc_phi(eps_t, fy)
Mn           = calc_Mn(As, fy, d, a)
phi_Mn       = phi * Mn
DCR_flexion  = Mu / phi_Mn
As_min       = calc_As_min(fc, fy, bw, d)

# Paso 2: cortante
rho_w        = As / (bw * d)
lambda_s     = calc_lambda_s(d)
Vc           = calc_Vc(lambda_s, rho_w, fc, bw, d)
Vs           = calc_Vs(Av_per_s, fyt, d)
phi_Vn       = 0.75 * (Vc + Vs)
DCR_cortante = Vu / phi_Vn
s_max        = calc_s_max(Vs, fc, bw, d)

# Paso 3: torsión
Tth          = calc_umbral_torsion(fc, bw, h)
if Tu > 0.75 * Tth:
    At_per_s = calc_At(Tu, Ao, fyt)
    Al       = calc_Al(At_per_s, ph, fyt, fy)
    DCR_VT   = check_interaccion_VT(Vu, Tu, bw, d, Vc, fc, Aoh, ph)

# Paso 4: servicio
h_min        = calc_h_min(L, apoyo)
ok_servicio  = (h >= h_min)

# Paso 5: desarrollo
ld           = calc_ld(fy, fc, db, psi_t, psi_e, psi_s, psi_g)

# Paso 6: detallado
sep_libre    = calc_separacion(bw, cc, dbe, db, n_barras)
ok_detalle   = (sep_libre >= max(db, 2.5)) and (cc >= 4.0)

# Resultado final
overall_DCR  = max(DCR_flexion, DCR_cortante, ...)
status       = "PASS" if overall_DCR < 1.0 else "FAIL"
```

---

## El loop de diseño

La clave es que esto **no se resuelve una sola vez** — es iterativo:

```
1. Proponer una sección (bw, h) y un refuerzo (As, Av/s)
2. Correr la cadena de cálculo
3. Si DCR > 1.0 en algún paso → aumentar lo que falló:
   - DCR_flexion > 1.0  → agregar barras longitudinales o aumentar h
   - DCR_cortante > 1.0 → estribos más cercanos o más ramas
   - DCR_torsion > 1.0  → estribos cerrados, más acero longitudinal
4. Si todos los DCR < 0.7 y la sección es grande → reducir (optimizar)
5. Repetir hasta que todos los DCR estén entre 0.75 y 1.0
```

El objetivo del endpoint de la API es **automatizar el paso 2** para cualquier viga de ETABS: tú propones el refuerzo, la API calcula todos los DCR y te dice qué falló y por qué.

---

## Glosario rápido

| Término | Traducción práctica |
|---|---|
| Momento (Mu) | Qué tanto quiere doblarse la viga |
| Cortante (Vu) | Qué tanto quiere partirse la viga verticalmente |
| Torsión (Tu) | Qué tanto quiere girar la viga sobre su eje |
| Acero longitudinal | Las barras que van a lo largo de la viga |
| Estribo | Los aros perpendiculares que abrazan las barras longitudinales |
| Refuerzo a compresión | Barras en la zona superior (donde el concreto comprime) — solo si el doblamiento es extremo |
| Eje neutro (c) | La línea donde la deformación es cero — arriba hay compresión, abajo hay tensión |
| Bloque de Whitney (a) | El modelo simplificado del bloque de compresiones |
| φ (phi) | Factor de seguridad que penaliza la resistencia teórica |
| DCR | Demand-to-Capacity Ratio — el número que dices si algo falla o no |
| f'c | Resistencia a compresión del concreto (kg/cm²) |
| fy | Límite de fluencia del acero de refuerzo (kg/cm²) |
| As | Área de acero longitudinal en tensión (cm²) |
| Av/s | Área de estribo dividida entre su espaciamiento — densidad del refuerzo transversal |
