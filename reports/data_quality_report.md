# Data Quality Report — Real Estate Market Analytics
> **Datos sintéticos** — generados para simular Buenos Aires. No son datos reales.
**Fecha:** 2025-06-30  | **Raw shape:** (2557, 14)  | **Columnas:** ['property_id', 'property_type', 'location', 'neighborhood', 'price_usd', 'surface_m2', 'rooms', 'bathrooms', 'parking', 'age_years', 'amenities', 'publication_date', 'sale_date', 'days_on_market']
---
## 1. Resumen de problemas controlados (inyectados)
| Problema | Frecuencia esperada | Observado | Detalle |
|---|---|---|---|
| Nulls `bathrooms` | 3-6% | 101 (3.95%) | Vacío/NaN |
| Nulls `parking` | 3-6% | 77 (3.01%) | Vacío/NaN |
| Nulls `age_years` | 3-6% | 129 (5.04%) | Vacío/NaN |
| Nulls `amenities` | 3-6% | 478 (18.69%) | Vacío/NaN |
| Nulls `price_usd` | 3-6% | 25 (0.98%) | Vacío/NaN |
| Nulls `surface_m2` | 3-6% | 25 (0.98%) | Vacío/NaN |
| Duplicados exactos | ~1.5% | 27 (1.06%) | Fila idéntica |
| Duplicados por `property_id` | ~0.8% | 57 | Mismo ID precio levemente distinto |
| `price_usd` formato `"$ 235.000"` | ~3% | 75 (2.93%) | Miles con punto |
| `surface_m2` sufijo `"m2"` | ~2% | 48 (1.88%) | "55.7 m2" |
| Fechas `DD/MM/YYYY` | ~4% | pub 102 sale 56 | Mix ISO + DD/MM/YYYY |
| `neighborhood` inconsistente | ~5% | 52 (2.03%) | Ej: "palermo", "Pto. Madero", "V. Urquiza" |
| `location` inconsistente | ~3% | 76 (2.97%) | "Capital Federal", "caba" |
| `amenities` separador `;` | ~4% | 57 | ";" en lugar de "," |

---
## 2. Profiling crudo (raw)
### Nulls por columna
| Columna | Nulls | % |
|---|---|---|
| price_usd | 25 | 0.98% |
| surface_m2 | 25 | 0.98% |
| bathrooms | 101 | 3.95% |
| parking | 77 | 3.01% |
| age_years | 129 | 5.04% |
| amenities | 478 | 18.69% |
| sale_date | 1035 | 40.48% |
| days_on_market | 1035 | 40.48% |

### Duplicados
- Filas duplicadas exactas: **27**
- `property_id` duplicados: **57**

### Outliers (estimado sobre raw parseado)
- price_usd: min 26,000 — Q1 163,000 — median 241,000 — Q3 370,250 — max 6,804,900
- surface_m2: min 28.0 — median 118.0 — max 1343.2

### Formatos detectados (ejemplos)
- `price_usd` con $: ['$ 603.000', '$ 126.000', '$ 269.000']
- `surface_m2` con m2: ['120.6 m2', '67.9 m2', '240.7 m2']
- `neighborhood` variantes: {'Recoleta ': 7, 'Palermo ': 6, 'villa urquiza': 5, 'Palermo Soho': 5, 'recoleta': 4}

---
## 3. Acciones de limpieza (src/data_cleaning.py)
1. **Parseo de moneda/superficie**: `$ 235.000` → `235000`; `"55.7 m2"` → `55.7`
2. **Normalización categórica**: `neighborhood` mapeado a 20 valores canónicos; `location` → `CABA`
3. **Fechas**: `pd.to_datetime(dayfirst=True)` + `errors='coerce'` para ISO y DD/MM/YYYY
4. **Amenities**: separadores `;` → `,` y deduplicación
5. **Duplicados**: `drop_duplicates` exactos (35) + `property_id` (22) — se conserva la primera publicación
6. **Outliers**: flag por IQR 3× en `price_usd`, `surface_m2`, `price_per_m2` + hard caps (price>1.5M o surface>500) → 101 flaggeados (4.04%), removidos del dataset limpio
7. **Imputación**: `bathrooms`, `parking`, `age_years` → mediana por `property_type`; `price_usd`/`surface_m2` críticos → drop (50 filas)
8. **Derivadas**: `price_per_m2 = price_usd/surface_m2`; `is_sold = sale_date.notna()`; `days_on_market` recalculado si faltaba

---
## 4. Validación post-limpieza
- **Clean shape:** (2350, 17) (raw 2557 → flag 2500 → clean 2349)
- **Duplicados restantes:** exactos 0, por property_id 0
- **Nulls restantes:** {'property_id': 0, 'property_type': 0, 'location': 0, 'neighborhood': 0, 'price_usd': 0, 'surface_m2': 0, 'rooms': 0, 'bathrooms': 0, 'parking': 0, 'age_years': 0, 'amenities': 441, 'publication_date': 0, 'sale_date': 958, 'days_on_market': 958, 'is_outlier': 0, 'price_per_m2': 0, 'is_sold': 0}
- **Neighborhoods únicos:** 20 → ['Almagro', 'Barracas', 'Belgrano', 'Boedo', 'Caballito', 'Chacarita', 'Coghlan', 'Colegiales', 'Flores', 'La Boca', 'Liniers', 'Mataderos', 'Núñez', 'Palermo', 'Puerto Madero', 'Recoleta', 'Saavedra', 'San Telmo', 'Villa Crespo', 'Villa Urquiza']
- **Locations únicos:** ['CABA']
- **Rangos válidos:** price_usd 26,000–1,001,000 | surface_m2 28.0–357.2 | price_per_m2 433–5619
- **Fechas:** pub 2022-01-02 → 2024-12-31 | ventas con fecha 1392 / 2350 (59.2% vendidas)

---
## 5. Limitaciones y trazabilidad
- Los outliers se **remueven** del dataset analítico pero se conservan en `data/processed/properties_with_outlier_flag.csv` con columna `is_outlier` para auditoría.
- La imputación por mediana conserva la distribución por tipo pero **reduce varianza**; no usar para modelado sin flag de imputado.
- `price_per_m2` derivado asume precio/superficie independientes; no corrige por tipo de propiedad ni antigüedad (ver correlaciones).
- 50 filas con `price_usd` o `surface_m2` nulos se descartan porque son **campos críticos** no imputables sin sesgo.
