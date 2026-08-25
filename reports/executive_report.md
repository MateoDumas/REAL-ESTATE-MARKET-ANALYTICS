# Real Estate Market Analytics — Informe Ejecutivo
### Buenos Aires (CABA) — Datos **sintéticos** | 2022–2024

> **ADVERTENCIA:** Todos los datos son **sintéticos** generados para simular el mercado porteño. No son datos reales y no deben usarse para decisiones de inversión sin validación externa. El proyecto demuestra capacidades de Data Analytics con problemas de calidad controlados y separación explícita entre *datos*, *análisis*, *inferencias* y *recomendaciones*.

---

## 1) Business Problem & Alcance

Una inmobiliaria quiere entender:
- qué zonas son más caras,
- cuánto cuesta el m²,
- qué características se asocian a precios más altos,
- qué tipos tienen mayor demanda,
- cómo evolucionan los precios,
- dónde hay oportunidades.

**Dataset limpio:** `data/processed/properties_clean.csv` — **2.350 propiedades** (tras limpieza), 20 barrios de CABA, 5 tipos (Departamento, Casa, PH, Loft, Duplex), período publicación 2022-01–2024-12, ventas hasta 2025-06.

**Filtros del dashboard:** barrio, tipo, precio, superficie, año.

---

## 2) Separación conceptual (obligatoria)

| Capa | Qué es | Ejemplo |
|---|---|---|
| **Datos** | Hechos observados tras limpieza | Precio mediano US$ 235.000; 59,2% vendidas |
| **Análisis** | Cálculos descriptivos | Boxplot precio por barrio; correlación superficie–precio r=0,80 |
| **Inferencias** | Interpretación de patrones (no causal) | “Zonas premium tienen mayor precio/m²; antigüedad se asocia a menor precio/m²” |
| **Recomendaciones** | Acciones sugeridas bajo supuestos explícitos | “Si buscás valor, priorizar Caballito/Villa Urquiza…” |

> **Correlación ≠ causalidad.** El informe distingue explícitamente.

---

## 3) DATOS — Hechos

### 3.1 KPIs globales (datos)
- **2.350** propiedades analizadas; **1.392 vendidas (59,2%)**
- **Average Price:** US$ 282.628 | **Median Price:** US$ 235.000 (P25 160k – P75 349k)
- **Price/m²:** media US$ 2.148 — mediana **US$ 2.030** (Q1 1.605 – Q3 2.616)
- **Superficie:** media 130,7 m² — mediana 116,7 m²
- **Days on Market (vendidas):** media **87,8** días — mediana **79** días
- **Crecimiento mediano 2022→2024:** precio **+5,4%** total (~2,6% anualizado); precio/m² **+2,7%**

### 3.2 Datos por barrio (ordenados por precio mediano)
| Barrio | Med. Price | Med. Price/m² | Vendidas |
|---|---|---|---|
| **Puerto Madero** | 428.000 | **3.680** | 51% |
| **Recoleta** | 343.000 | 3.019 | 60% |
| **Palermo** | 327.000 | 2.863 | 61% |
| **Belgrano** | 301.000 | 2.637 | 58% |
| **Núñez** | 287.000 | 2.375 | 54% |
| … | … | … | … |
| **Mataderos** | 117.796 | **1.110** | 63% |
| **La Boca** | 124.000 | 1.141 | 63% |

*Tabla completa en `reports/metrics_by_neighborhood.csv`.*

### 3.3 Datos por tipo
| Tipo | Med. Price | Med. Price/m² | Sup. media | Sold rate |
|---|---|---|---|---|
| **Casa** | 541.000 | 2.187 | 248 m² | 60% |
| **Duplex** | 320.000 | 2.060 | 155 m² | 57% |
| **PH** | 265.500 | 2.038 | 132 m² | 61% |
| **Departamento** | 200.000 | 1.959 | 105 m² | 59% |
| **Loft** | 153.000 | 2.171 | 73 m² | **63%** |

### 3.4 Calidad de datos (datos)
- Raw 2.557 → 35 duplicados exactos + 22 por `property_id` removidos
- 101 outliers flaggeados (4%) por IQR 3× + hard caps; 50 filas con precio/superficie nulos descartadas
- 2,9% precios con formato `"$ 235.000"`, 1,9% superficies `"m2"`, 4% fechas `DD/MM/YYYY` normalizados
- Post-limpieza: **0** duplicados, **0** barrios inconsistentes, **0** nulls críticos

---

## 4) ANÁLISIS — Qué muestran las visualizaciones

- **Distribución:** precios sesgados a la derecha (cola premium); price/m² más simétrico pero con cola alta en Puerto Madero.
- **Boxplots por barrio:** dispersión mucho mayor en Palermo/Recoleta (premium heterogéneo) vs. Mataderos/La Boca (compacto y bajo).
- **Boxplots por tipo:** Casa domina precio absoluto (por superficie); Price/m² más homogéneo entre tipos (~1.950–2.190) — el tipo explica menos que la ubicación.
- **Scatter Price vs Surface:** relación lineal clara con banda ancha por barrio.
- **Price/m² vs Age:** nube con pendiente negativa suave.
- **Correlación (Pearson):** matriz en `reports/correlation_pearson.csv` — ver §5.
- **Evolución temporal:** mediana mensual oscilante 197k–278k sin tendencia fuerte en sintéticos; volumen estable ~50–78/mes; Days on Market estable ~80–90.

*Figuras estáticas: `reports/figures/01–07_*.png` · Interactivas Plotly: `plotly_*.html`*

---

## 5) INFERENCIAS — Qué nos dice el análisis (con limitaciones)

> **Leé esto como hipótesis, no como causalidad probada.**

**Correlaciones (Pearson, n=2.350, p<0,001 salvo parking):**

- **surface_m2 ↔ price: r = 0,80 (Spearman 0,77)** — asociación fuerte. A mayor superficie, mayor precio. Pero **rooms r=0,69** y **bathrooms r=0,56** están colineales con superficie (rooms↔surface r=0,84). No se puede atribuir efecto independiente sin modelo multivariado.
- **age_years ↔ price: r = -0,10 (débil)**; **age ↔ price_per_m2: r = -0,24 (moderada)** — sugiere que la antigüedad se asocia más a menor valor por m² que a precio absoluto (casas antiguas grandes compensan). Confundidor: barrios premium tienen stock más nuevo.
- **parking ↔ price: r ≈ 0** — sin asociación lineal en sintéticos (distribución cochera no ligada a precio en simulación).
- **days_on_market ↔ price: r = 0,05** — sin asociación relevante.

**Patrones por segmento (inferencias):**

1. **Zonas premium claras:** Puerto Madero (+81% sobre mediana CABA en price/m²), Recoleta, Palermo, Belgrano. Pagan “marca barrio” más que superficie.
2. **Zonas “value” (price/m² bajo + demanda media-alta):** Mataderos (1.110), La Boca (1.141), Liniers (1.129) — precio de entrada bajo; sold_rate 63% indica rotación.
3. **Demanda proxy (sold_rate):** Coghlan **68,5%**, Caballito **64,4%**, Boedo 64% lideran sold_rate; Liniers 39,5% y Puerto Madero 51% los más bajos. No es demanda real de mercado (es tasa de venta en sintéticos) — útil solo comparativo.
4. **Sobrevaloradas potenciales (heurística):** propiedades con **price_per_m2 > Q3+1.5·IQR por barrio** y **DOM >120 días** — se detectan ~40 casos (ej. Palermo 950k/110m² ~8.600/m²). Requiere tasación.
5. **Tipos:** Casa tracciona ticket alto por m² construídos; Loft ticket bajo pero price/m² competitivo (2.171) y **mayor sold_rate (63%)** — nicho jóvenes/profesionales (inferencia de simulación, no encuesta).

**Limitaciones explícitas (críticas):**
- Relaciones **inyectadas** en generación (precio = base_barrio × superficie × factor_antigüedad × ruido). Hallazgos **replican supuestos** — no validan mercado real.
- **Variables omitidas:** amenities sin cuantificar, piso, orientación, subte, expensas, estado, oferta macro — sesgo por omisión.
- **Colinealidad** surface–rooms–bathrooms infla correlaciones bivariadas.
- **Outliers removidos (4%)** y 50 nulls críticos descartados — sensibilidad al umbral IQR 3×.
- **Tasa de venta sintética** no es market share real; no hay estacionalidad macro real.

---

## 6) BUSINESS INSIGHTS — Respuesta a “What does the data tell us about the real estate market?”

**En este mercado sintético porteño:**

- El mercado está **segmentado por barrio** más que por tipo. Pagarás ~3× más por m² en Puerto Madero que en Mataderos por una propiedad comparable.
- **Superficie es el principal predictor descriptivo del precio** (r=0,80), pero el **price/m² está gobernado por barrio y antigüedad**, no por tamaño.
- **Antigüedad deprecia valor por m²** (~0,6% anual en simulación, r=-0,24), menos visible en precio absoluto por efecto tamaño.
- **Liquidez es estable (~79 días medianos)** y >59% se vende; barrios de ticket medio (Caballito, Coghlan, Boedo) rotan más rápido que el ultra-premium.
- **No hay apreciación fuerte 2022–24 en sintéticos (+2,6% anual)** — coherente con simulación sin shock macro; la variación mensual es ruido muestral.
- **Oportunidad “value”** (alta demanda/price_m² bajo) aparece en sur-oeste (Mataderos, La Boca, Barracas, Flores) y en Caballito/Villa Urquiza (equilibrio precio-demanda).

---

## 7) RECOMENDACIONES — Separadas por stakeholder

> **Bajo supuesto:** el decisor acepta que los datos son sintéticos y busca **framework de decisión**, no consejo de inversión ejecutable sin due diligence.

### Para **Buyers** (compradores)
1. **Definí “presupuesto por m² objetivo” por barrio** (tabla §3.2). Si tu presupuesto es <US$ 180k, priorizá **Mataderos/La Boca/Liniers/Barracas** — entrada 110–145k por 90–110m². Validá conectividad y amenities in situ.
2. **Comprá superficie, no ambientes nominales.** Pagás 0,80 de correlación por m²; “2 ambientes de 40m² vs 3 de 55m²” el m² manda. Compará siempre `price_per_m2`.
3. **Antigüedad = margen de negociación.** Propiedades >30 años con price/m² >2.200 en Palermo/Recoleta están por encima de tendencia — pedí tasación y descontá 0,5–0,8%/año.
4. **Evitá sobrepagar en premium sin diferencial:** Puerto Madero 3.680/m² solo se justifica si valorás amenities de torre + frente al dique. Si no, Palermo/Recoleta dan 18–22% menos por m² con liquidez similar.

### Para **Sellers** (vendedores)
1. **Tasá por m² de barrio, no por precio absoluto.** Usá mediana de tu barrio (dashboard) × tu superficie × ajuste antigüedad. Precio fuera de ±15% de esa banda alarga DOM >120 días (dato: sin correlación precio–DOM, pero outliers de precio quedan sin vender).
2. **Timing:** no hay estacionalidad fuerte en datos; no esperes “mes caro”. Publicá cuando tengas fotos/planos profesionales — DOM mediano 79 días, el 25% vende en <45 días con precio en mediana.
3. **Tipo Casa/PH:** destacá m² y cochera/jardín — son los que sostienen ticket alto (Casa 541k median). Loft: apuntá a ticket <170k y destacá precio/m² competitivo.

### Para **Real Estate Agents** (inmobiliaria)
1. **Segmentá cartera:**
   - **Premium (P. Madero/Recoleta/Palermo/Belgrano):** estrategia margen alto, DOM 72–83d, buyer extranjero/inversor. Marketing visual premium.
   - **Value (Mataderos/La Boca/Barracas/Flores):** volumen y rotación (sold_rate 59–63%), buyer primer vivienda. Mensaje “m² accesible + conectividad”.
   - **Equilibrio (Caballito/Coghlan/Colegiales):** 62–68% sold_rate + price/m² medio — donde más cierres por mes.
2. **Alertas de sobrevalor:** flagueá automáticamente propiedades con `price_per_m2 > P75_barrio ×1.35` y DOM >90d para revisión de precio semanal.
3. **KPIs a monitorear en dashboard (semanal):** Median Price, Median Price/m², Avg DOM, Sell-through rate por barrio y por tipo. Cortá por filtros de precio/superficie para detectar desvíos.
4. **No vendas correlación como causalidad:** en pitch, aclará que “más ambientes se asocia a mayor precio porque son más grandes” — evitá prometer “agregar un baño sube X%” sin modelo hedónico.
5. **Próximos pasos analíticos:** modelo hedónico multivariado (regresión con dummies de barrio + log(superficie) + antigüedad) para aislar efecto marginal; y scoring de leads con DOM.

---

## 8) Trazabilidad & Reproducibilidad

- **Generación:** `generate_data.py` (seed 42) → `data/raw/{properties,locations,transactions}.csv`
- **Limpieza:** `src/data_cleaning.py` → `data/processed/properties_clean.csv` + `properties_with_outlier_flag.csv`
- **Métricas:** `src/metrics.py` → `reports/{metrics,metrics_by_*.csv,price_evolution_monthly.csv}`
- **EDA/Correlaciones:** `src/eda.py` → `reports/correlation_*.csv` + `demand_by_neighborhood.csv`
- **Figuras:** `src/visualizations.py` → `reports/figures/*.png` + `*.html` (Plotly)
- **Dashboard:** `dashboard/app.py` — `streamlit run dashboard/app.py`
- **Calidad:** `reports/data_quality_report.md`

**Re-ejecutar:**
```bash
python generate_data.py
python src/data_cleaning.py
python src/data_quality_report.py
python src/metrics.py
python src/eda.py
python src/visualizations.py
streamlit run dashboard/app.py
```

---

## 9) Riesgos & Próximos pasos

- Validar con **datos reales** (ej. Zonaprop/Argenprop scraping con cumplimiento legal) antes de cualquier decisión.
- Enriquecer con **geolocalización, amenities cuantificadas, distancia a subte, expensas, piso**.
- Modelado predictivo (hedónico) y clustering de barrios por perfil de buyer.
- Automatizar ingesta mensual y alertas de desvío de price/m².

---

*Informe generado 2025-06-30 — Proyecto “Real Estate Market Analytics” — Datos sintéticos con fines educativos.*
