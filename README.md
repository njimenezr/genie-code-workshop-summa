# Workshop Genie Code — Summa

Workshop práctico de **Genie Code** en **Databricks Free Edition** para el equipo de datos de Summa (Medellín).
Cada participante trabaja en su propio workspace gratuito con datos **100% sintéticos** de un centro de servicios
compartidos: Finanzas, Gestión Humana, Abastecimiento (Source-to-Pay) y TI.

**Guía interactiva:** https://njimenezr.github.io/genie-code-workshop-summa/

**¿Tu red bloquea la guía?** Descarga la versión offline (un solo HTML): [`guia_offline/guia_workshop_summa.html`](guia_offline/guia_workshop_summa.html). Instrucciones en [`guia_offline/README.md`](guia_offline/README.md).

## Agenda (~2,5 h)

| Bloque | Duración | Qué pasa |
|---|---|---|
| 0 · Arranque | 25 min | Todos juntos: Free Edition, clonar el repo, generar datos, primeros pasos con Genie Code |
| Track por rol | 110 min | Cada persona sigue el track de su rol, a su ritmo |
| Cierre | 15 min | Cada track comparte un hallazgo y dónde lo aplicaría el lunes |

| Track | Para quién | Qué construyes |
|---|---|---|
| ⚙️ Ingeniería de datos | Ingenieros de datos | Ingesta de facturas electrónicas en capas bronze, silver y gold, Lakeflow Pipeline con expectations, revisión de un notebook legacy, Job de cierre mensual |
| 📊 Analítica y BI | Analistas, BI | KPIs de ANS, NPS y primer contacto; conciliación del reporte Excel de Gestión Humana; Metric Views; Genie Agent; dashboard AI/BI; AI Functions |
| 🧠 Ciencia de datos | Científicos de datos | Análisis exploratorio con el agente, clasificación de casos, pronóstico de demanda de la mesa, riesgo de rotación con MLflow y Unity Catalog, facturas anómalas |
| 🛡️ Gobierno y calidad | Gobierno de datos | DQX (perfilamiento y reglas), scorecard de calidad, tags de datos sensibles, máscaras de columna, filtros de fila por empresa cliente, linaje |

## Antes de llegar

1. Crea tu cuenta en **Databricks Free Edition**: https://www.databricks.com/learn/free-edition
2. Ten a mano los fundamentos de Databricks (Unity Catalog, notebooks, SQL Editor).

## Paso a paso del arranque

1. En tu workspace: **Workspace → Home → Create → Git folder** y pega
   `https://github.com/njimenezr/genie-code-workshop-summa`.
2. Abre `00_setup_datos_summa`, selecciona **Serverless** y haz clic en **Run all** (unos 3 minutos).
3. Abre la guía interactiva y empieza por **0 · Arranque**.

## Qué crea el setup

| Objeto | Descripción |
|---|---|
| `workspace.summa.dim_empresa_cliente` | 12 empresas cliente ficticias (cemento, energía, infraestructura, aviación…) en CO, PA, US, HN, DO, PE |
| `workspace.summa.dim_colaborador` | ~3.200 colaboradores (con datos personales sintéticos) |
| `workspace.summa.fact_nomina` | ~31.500 liquidaciones mensuales, de enero a noviembre de 2026 |
| `workspace.summa.dim_proveedor` | 1.500 proveedores con NIT y estado de debida diligencia |
| `workspace.summa.fact_orden_compra` | 20.000 órdenes de compra (por catálogo y fuera de catálogo) |
| `workspace.summa.fact_factura_proveedor` | ~16.900 facturas de proveedor |
| `workspace.summa.fact_caso_mesa_ayuda` | 60.000 casos de las mesas de TI, Gestión Humana, Finanzas y Abastecimiento |
| `/Volumes/workspace/summa/raw/facturas_electronicas/` | 12 archivos JSON de facturación electrónica (diciembre 2026) |
| `/Volumes/workspace/summa/raw/reportes_excel/` | Reporte mensual de Gestión Humana "hecho en Excel" (agosto 2026) |

Los datos traen **problemas de calidad a propósito**. Encontrarlos con Genie Code es parte del workshop.

## Contenido del repo

```
00_setup_datos_summa.py      Notebook de setup (correr una vez)
context_pack/                Instrucciones de Genie Code: glosario y convenciones
legacy/                      Notebook legacy de conciliación (track de Ingeniería)
index.html, img/             Guía interactiva (GitHub Pages)
guia_offline/                La misma guía en un solo HTML para abrir sin internet
data/tracks.json             Contenido de los tracks
tools/                       Scripts que generan tracks.json, index.html y la guía offline
```

Para editar el contenido: modifica `tools/build_tracks.py` y corre
`python3 tools/build_tracks.py && python3 tools/build_static.py`.

## Límites de Free Edition que conviene conocer

Solo hay serverless, un SQL warehouse 2X-Small, un pipeline activo por tipo y una cuota diaria de uso justo.
Knowledge Assistant no está disponible. Detalle: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations

---
Datos 100% sintéticos. Las empresas, personas, NIT y proveedores son ficticios.
