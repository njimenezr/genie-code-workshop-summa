"""Genera data/tracks.json con el contenido de los tracks del workshop Genie Code Summa.

Uso:  python3 tools/build_tracks.py && python3 tools/build_static.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = "https://docs.databricks.com/aws/en"


def S(title, description, prompt, expected, tips, warning=None):
    return dict(title=title, description=description, prompt=prompt.strip(), expectedOutput=expected,
                tips=tips, warningNote=warning)


REFLEXION = S(
    "Reflexión: ¿dónde aplicas esto el lunes?",
    "Cierra el track pensando en tu trabajo real. Usa Genie Code para convertir lo que hiciste hoy en un plan para un proceso de Summa.",
    """
Con base en todo lo que construimos en esta sesión, ayúdame a armar un plan de 3 pasos para aplicar
lo mismo en un proceso real de mi equipo: [describe aquí tu proceso, por ejemplo "el reporte mensual de
rotación que hoy hacemos en Excel" o "la validación de proveedores antes de pagar"].
Para cada paso dime: qué construir en Databricks, qué funcionalidad de Genie Code me ahorra más tiempo,
y qué riesgo o dependencia debo resolver primero.
""",
    "Un plan corto, concreto y aterrizado a tu proceso. Compártelo con el grupo en el cierre.",
    ["Escribe el proceso con tus palabras: Genie Code funciona mejor con contexto real que con descripciones genéricas."],
)

# ---------------------------------------------------------------------------
# Track 0 — Arranque (todos)
# ---------------------------------------------------------------------------
arranque = dict(
    id="arranque", title="0 · Arranque", subtitle="Free Edition, datos y primeros pasos con Genie Code",
    description="Todos juntos (25 min). Crea tu workspace gratuito, clona el repo, genera los datos sintéticos de Summa y aprende a trabajar con Genie Code: modo agente, menciones con @, comandos con / e instrucciones de usuario.",
    icon="🚀", color="#FF3621", estimatedMinutes=25,
    steps=[
        S("Crea tu workspace de Databricks Free Edition",
          "Entra a la página de Free Edition y regístrate con tu correo (personal o corporativo). En 1–2 minutos tienes tu propio workspace, con serverless y Genie Code incluidos.",
          """
1. Abre https://www.databricks.com/learn/free-edition y haz clic en "Sign up".
2. Regístrate con tu correo y verifica el código que te llega.
3. Cuando cargue el workspace, revisa que veas en la barra lateral: Workspace, Catalog, SQL Editor, Jobs & Pipelines.
""",
          "Tu workspace abierto en el navegador con la página de inicio de Databricks.",
          ["Si ya tienes cuenta de Free Edition, úsala.",
           f"Límites de Free Edition: {DOCS}/getting-started/free-edition-limitations"]),
        S("Clona el repo del workshop como Git folder",
          "El repo trae el notebook de setup, el código legacy y el context pack de Summa.",
          """
1. Ve a Workspace → Home (tu carpeta de usuario).
2. Clic en "Create" → "Git folder".
3. Git repository URL: https://github.com/njimenezr/genie-code-workshop-summa
4. Clic en "Create Git folder".
""",
          "Una carpeta genie-code-workshop-summa en tu Home con 00_setup_datos_summa, legacy/ y context_pack/.",
          [f"Git folders: {DOCS}/repos/git-operations-with-repos"]),
        S("Genera tus datos (Run all)",
          "Abre 00_setup_datos_summa, conéctalo a Serverless y ejecuta todo. Crea 7 tablas en workspace.summa, un Volume con archivos crudos y copia el context pack a tus instrucciones de Genie Code.",
          """
1. Abre el notebook 00_setup_datos_summa.
2. Arriba a la derecha selecciona "Serverless" como compute.
3. Clic en "Run all".
4. Mientras corre (~2–3 min), lee el glosario en context_pack/instrucciones_genie_code_summa.md.
""",
          "✅ para las 7 tablas (dim_empresa_cliente, dim_colaborador, fact_nomina, dim_proveedor, fact_orden_compra, fact_factura_proveedor, fact_caso_mesa_ayuda), el Volume raw y las instrucciones de Genie Code.",
          ["Los datos tienen problemas de calidad a propósito. No los arregles todavía: encontrarlos es parte del workshop.",
           "Si la copia de instrucciones falla, pégalas a mano: Genie Code → ⚙️ → Instructions."]),
        S("Conoce Genie Code: chat, modo agente, @ y /",
          "Abre un notebook nuevo y el panel de Genie Code (ícono ✨ arriba a la derecha). Activa el modo Agent. El modo agente planea, escribe celdas, las ejecuta y corrige errores solo.",
          """
@dim_empresa_cliente @fact_caso_mesa_ayuda
Explícame qué contienen estas dos tablas, cómo se relacionan y muéstrame
el número de casos por empresa y torre en 2026. Usa el glosario de mis instrucciones.
""",
          "Genie Code describe las tablas, propone un JOIN por empresa_id, crea y ejecuta una celda con el conteo y lo explica en español.",
          ["@ referencia tablas, archivos y notebooks. / abre comandos: /explain, /fix, /doc, /optimize, /findTables.",
           "Revisa el plan que propone antes de aprobarlo: tú sigues siendo el responsable del código.",
           f"Genie Code: {DOCS}/genie-code"]),
        S("Diagnostica un error",
          "Ejecuta una consulta con un error a propósito y usa Diagnose Error para que Genie Code la corrija.",
          """
SELECT empresa, COUNT(*) AS casos
FROM workspace.summa.fact_caso_mesa_ayuda
WHERE fecha_apertura >= '2026-09-01'
GROUP BY empresa
""",
          "La celda falla (la columna se llama empresa_id). Clic en 'Diagnose error': Genie Code explica la causa y propone el fix.",
          ["Diagnose Error funciona en notebooks y en el SQL Editor."]),
        S("Elige tu track",
          "Vuelve a la página principal de esta guía y elige el track de tu rol. Cada track dura ~110 minutos. Si terminas antes, prueba los pasos de otro track.",
          "⚙️ Ingeniería · 📊 Analítica y BI · 🧠 Ciencia de datos · 🛡️ Gobierno y calidad",
          "Estás en el track que más se parece a tu día a día.",
          ["No hay un único resultado correcto: lo que importa es que entiendas qué genera Genie Code y por qué."]),
    ],
    faq=[
        dict(question="No me aparece Serverless", answer="Free Edition solo tiene serverless; si no aparece, refresca la página o espera 1–2 minutos después de crear el workspace."),
        dict(question="Genie Code no responde o dice que alcanzó un límite", answer="Free Edition tiene una cuota diaria de uso justo. Espera unos minutos y reintenta con prompts más concretos."),
    ],
)

# ---------------------------------------------------------------------------
# Track Ingeniería
# ---------------------------------------------------------------------------
ingenieria = dict(
    id="ingenieria", title="Ingeniería de datos", subtitle="Del JSON de facturación electrónica al cierre mensual",
    description="Ingesta de facturas electrónicas en capas bronze, silver y gold, Lakeflow Pipeline con expectations, revisión y optimización de un notebook legacy de conciliación, y un Job de cierre mensual. Todo con el modo agente de Genie Code.",
    icon="⚙️", color="#FF6D00", estimatedMinutes=110,
    steps=[
        S("Explora el landscape de datos",
          "Antes de construir, entiende qué hay. Pide a Genie Code un perfil de todas las tablas y un modelo de relaciones.",
          """
Explora todas las tablas del schema workspace.summa. Para cada una dime: número de filas, llave primaria
probable, llaves foráneas hacia otras tablas, columnas con nulos y rango de fechas.
Al final dibújame el modelo de relaciones como un diagrama Mermaid.
""",
          "Una tabla resumen por tabla y un diagrama Mermaid con empresa → colaborador → nómina, proveedor → orden → factura y empresa → caso.",
          ["El modo agente puede ejecutar varias celdas seguidas; revisa cada una.",
           "Si te habla de inconsistencias (duplicados, nulos), anótalas: las usarás más adelante."]),
        S("Ingesta bronze de facturas electrónicas",
          "En el Volume hay 12 archivos JSON (uno por día de diciembre) con facturas electrónicas anidadas. Llévalos a una tabla bronze sin perder nada.",
          """
Lee los archivos JSON de /Volumes/workspace/summa/raw/facturas_electronicas/ con read_files
(o Auto Loader) y crea la tabla workspace.summa.bronze_factura_electronica.
Requisitos: conservar el registro crudo, agregar columnas _archivo_origen y _fecha_ingesta,
y guardar en _rescued_data cualquier campo que no cuadre con el esquema. Muéstrame cuántos registros
llegaron por archivo y cuántos tienen _rescued_data.
""",
          "Tabla bronze con ~1.800 registros, metadatos de archivo y algunas filas con _rescued_data (montos que llegaron como texto con coma decimal).",
          [f"read_files: {DOCS}/sql/language-manual/functions/read_files",
           "Pregúntale a Genie Code la diferencia entre read_files y Auto Loader y cuándo usar cada uno."]),
        S("Silver: aplanar, tipar y validar",
          "Convierte el JSON anidado en una tabla limpia y separa lo que no pasa las validaciones.",
          """
Crea workspace.summa.silver_factura_electronica a partir de la bronze:
- Aplana emisor, receptor y totales; explota detalle en una tabla hija silver_factura_detalle.
- Separa el NIT del emisor en nit y digito_verificacion y valida el DV con el algoritmo de la DIAN.
- Convierte valor_total a DECIMAL(18,2) aunque venga como texto con coma decimal.
- Deduplica por cufe.
Las facturas con NIT nulo, DV inválido o sin orden_compra van a silver_factura_cuarentena con una
columna motivo_rechazo. Dame el conteo de válidas vs. cuarentena por motivo.
""",
          "Dos tablas silver y una de cuarentena (~5% de los registros) con motivos claros: NIT faltante, monto mal formado o sin orden de compra.",
          ["Pide que la validación del DV quede como una función SQL de Unity Catalog reutilizable (workspace.summa.fn_dv_nit): la usarás en Gobierno.",
           f"Funciones SQL en UC: {DOCS}/udf/unity-catalog"]),
        S("Conviértelo en un Lakeflow Pipeline con expectations",
          "Lo que hiciste en notebook pásalo a un pipeline declarativo con reglas de calidad. Crea un pipeline nuevo (Jobs & Pipelines → Create → ETL pipeline) y usa Genie Code dentro del editor.",
          """
En este pipeline crea, en SQL, el flujo bronze → silver de facturas electrónicas que hicimos en el notebook:
- bronze_factura_electronica_sdp como streaming table con read_files desde el Volume.
- silver_factura_electronica_sdp con expectations:
  nit_presente (EXPECT emisor_nit IS NOT NULL) ON VIOLATION DROP ROW,
  valor_positivo (valor_total > 0) ON VIOLATION DROP ROW,
  con_orden (orden_compra IS NOT NULL) solo para monitorear (sin drop).
- Una materialized view gold_facturacion_diaria por empresa, día y moneda.
Catálogo workspace, schema summa.
""",
          "Pipeline con 3 datasets que corre en serverless. En la gráfica del pipeline ves los registros que pasan y fallan cada expectation.",
          ["Free Edition permite un pipeline activo por tipo. Si ya tienes uno, bórralo o reutilízalo.",
           f"Expectations: {DOCS}/ldp/expectations",
           f"Lakeflow Pipelines Editor: {DOCS}/ldp/multi-file-editor"],
          "Si el pipeline falla por cuota, sigue con el paso 5 y vuelve después."),
        S("Revisa y optimiza el notebook legacy de conciliación",
          "Abre legacy/conciliacion_facturas_v1. Finanzas dice que tarda mucho y que los totales no cuadran. No lo leas tú: pídele a Genie Code una revisión de código.",
          """
Revisa este notebook como lo haría un ingeniero senior. Encuentra:
1. Problemas de rendimiento.
2. Errores de lógica de negocio que expliquen por qué a Finanzas no le cuadran los totales.
3. Casos que el código ignora en silencio.
Luego reescríbelo en PySpark o SQL sin bucles, con la misma salida corregida, y compara los resultados
v1 vs. v2 en una tabla.
""",
          "Al menos 5 problemas (rendimiento y negocio), entre ellos el que explica por qué casi todas las facturas salen DIFERENCIA, y una v2 en Spark que corre en segundos.",
          ["Prueba también /optimize sobre una celda concreta.",
           "Pregunta '¿por qué casi todas las facturas salen DIFERENCIA?' antes de pedir el rewrite: así ves el razonamiento."]),
        S("Gold: conciliación de tres vías y facturas duplicadas",
          "Construye la tabla que Cuentas por Pagar necesita para el cierre: cada factura contra su orden de compra, más alertas de pago duplicado.",
          """
Crea workspace.summa.gold_conciliacion_facturas uniendo fact_factura_proveedor con fact_orden_compra
y dim_proveedor. Para cada factura calcula: diferencia_pct contra la orden (sobre valor bruto, sin IVA),
estado_conciliacion (OK si |diferencia_pct| <= 2%, DIFERENCIA, SIN_ORDEN), flag posible_duplicada
(mismo proveedor_id + numero_factura) y flag proveedor_sin_debida_diligencia.
Después dame un resumen por empresa y moneda con el monto en riesgo por pagos duplicados ya pagados.
""",
          "120 facturas duplicadas (70 ya pagadas dos veces), ~80 con diferencia mayor al 2%, 50 sin orden, y el monto en riesgo por empresa y moneda.",
          ["Pide que use liquid clustering por empresa_id y fecha_emision y que te explique por qué no conviene particionar.",
           f"Liquid clustering: {DOCS}/delta/clustering"]),
        S("Orquesta el cierre mensual como Job",
          "Arma un Job que corra el pipeline, la conciliación y una validación final, programado para el primer día hábil del mes.",
          """
Crea un Job de Lakeflow llamado "cierre_mensual_cxp" con estas tareas:
1. Ejecutar el pipeline de facturas electrónicas.
2. Ejecutar un notebook que recalcula gold_conciliacion_facturas.
3. Una tarea SQL que falle si hay facturas duplicadas pagadas en el mes (para que el Job quede en rojo y alerte).
Programación: día 1 de cada mes a las 6:00 a.m. hora de Bogotá. Notificación por correo si falla.
Dame el JSON o YAML del Job y dime cómo crearlo desde la UI.
""",
          "Definición de Job con 3 tareas dependientes y su schedule. Puedes crearlo en Jobs & Pipelines → Create → Job.",
          ["Free Edition limita a 5 tareas concurrentes: suficiente para este Job.",
           f"Jobs: {DOCS}/jobs"]),
        S("Documenta lo que construiste",
          "Que el próximo ingeniero no tenga que adivinar. Genie Code puede documentar notebooks y tablas.",
          """
/doc
Además, genera un README en markdown para este flujo de facturación electrónica: objetivo, tablas
por capa (bronze, silver, gold), reglas de calidad, cómo correrlo y cómo reprocesar un día.
Agrega comentarios de tabla y columna (COMMENT ON) a las tablas silver y gold que creamos.
""",
          "Celdas documentadas, un README y comentarios visibles en Catalog Explorer.",
          ["En Catalog Explorer también puedes usar 'AI generate' para comentarios de columnas."]),
        REFLEXION,
    ],
    faq=[
        dict(question="read_files no encuentra los archivos", answer="Verifica la ruta exacta: /Volumes/workspace/summa/raw/facturas_electronicas/. Si no existe, vuelve a correr el setup."),
        dict(question="El modo agente ejecuta celdas que no quiero", answer="Puedes rechazar cada paso del plan o pedirle 'muéstrame el código sin ejecutarlo'."),
    ],
)

# ---------------------------------------------------------------------------
# Track Analítica y BI
# ---------------------------------------------------------------------------
bi = dict(
    id="analitica-bi", title="Analítica y BI", subtitle="Del reporte en Excel a un Genie Agent de Gestión Humana",
    description="SQL desde lenguaje natural, análisis de ANS de las mesas de ayuda, conciliación contra el reporte Excel de Gestión Humana, Metric Views, un Genie Agent para el área y un dashboard AI/BI generado por Genie Code.",
    icon="📊", color="#00A972", estimatedMinutes=110,
    steps=[
        S("De pregunta de negocio a SQL",
          "Abre el SQL Editor (barra lateral), elige el warehouse serverless y abre Genie Code. Pregunta como lo haría un líder de servicio.",
          """
¿Cuál es el % de cumplimiento de ANS, el % de resolución en primer contacto y el NPS por torre
y por mes en 2026? Usa las definiciones de mis instrucciones. Ordena por torre y mes.
""",
          "Una consulta sobre fact_caso_mesa_ayuda con ANS ~91%, NPS calculado como % promotores − % detractores y resultado por torre y mes.",
          ["Revisa cómo calculó el NPS: si promedió el puntaje, corrígelo. Ese es el tipo de error que un analista debe atrapar.",
           f"Genie Code en el SQL Editor: {DOCS}/genie-code/use-genie-code"]),
        S("Encuentra la anomalía",
          "Algo pasó en algún momento del año en una de las mesas. Investígalo con Genie Code sin decirle dónde está.",
          """
Revisa el cumplimiento de ANS semanal por torre en 2026 y dime si hay alguna semana anómala.
Si la hay, haz drill-down por canal, prioridad y empresa para explicar qué pasó, y estima cuántos
casos incumplieron ANS por encima de lo normal.
""",
          "Una torre y una semana concretas con una caída clara de ANS, explicada por canal y prioridad. Compara tu hallazgo con el de tu vecino.",
          ["Pídele que lo grafique: los resultados del SQL Editor tienen visualizaciones."]),
        S("Reconstruye el reporte Excel de Gestión Humana",
          "Gestión Humana arma a mano un reporte mensual en Excel. El de agosto está en el Volume. Reconstrúyelo con SQL y concílialo.",
          """
Lee el CSV /Volumes/workspace/summa/raw/reportes_excel/reporte_gestion_humana_2026-08.csv con read_files.
Luego calcula los mismos indicadores para agosto 2026 desde fact_nomina y dim_colaborador:
headcount, ingresos, retiros, rotación %, días de incapacidad, ausentismo % y costo de nómina devengado,
por empresa. Compara tu resultado contra el Excel en una sola tabla con la diferencia por indicador
y dime qué empresa no cuadra y por qué.
""",
          "Una tabla Excel vs. Databricks por empresa e indicador. Casi todo cuadra; una empresa no, y Genie Code te ayuda a explicar la causa raíz en los datos.",
          ["Ojo con la moneda: no sumes COP con USD.",
           "Este es el caso real que el equipo quiere resolver: pasar del Excel manual a datos gobernados en la capa gold."]),
        S("Metric View de Gestión Humana",
          "Define los KPIs una sola vez, gobernados en Unity Catalog, para que el dashboard, Genie y Excel usen la misma definición.",
          """
Crea una metric view workspace.summa.mv_gestion_humana en YAML sobre fact_nomina (deduplicada)
unida con dim_colaborador y dim_empresa_cliente.
Dimensiones: periodo, empresa, país, moneda, nivel, área, tipo_contrato.
Medidas: headcount (colaboradores distintos), costo_nomina_devengado, horas_extra,
dias_incapacidad, ausentismo_pct, salario_promedio.
Incluye sinónimos en español (por ejemplo "planta de personal" para headcount) y comentarios de cada medida.
Luego consúltala con MEASURE() para agosto por empresa.
""",
          "Una metric view creada con CREATE VIEW ... WITH METRICS LANGUAGE YAML y una consulta que devuelve los mismos números del Excel (ya sin el duplicado).",
          [f"Metric views: {DOCS}/metric-views",
           "Pregunta cómo manejar la deduplicación: en la fuente (una vista silver) o en el filtro de la metric view."]),
        S("Metric View de la mesa de ayuda",
          "Haz lo mismo para los indicadores de servicio.",
          """
Crea workspace.summa.mv_mesa_ayuda sobre fact_caso_mesa_ayuda con dim_empresa_cliente.
Dimensiones: fecha de apertura (día, semana, mes), torre, canal, prioridad, categoría, empresa.
Medidas: casos, pct_cumple_ans, pct_primer_contacto, nps (promotores − detractores), horas_promedio_resolucion.
""",
          "Una segunda metric view lista para el dashboard y el Genie Agent.",
          ["El NPS no es un promedio: define la medida con conteos condicionales."]),
        S("Crea un Genie Agent para Gestión Humana",
          "Este es el reemplazo del reporte en Excel: que el área pregunte en lenguaje natural sobre la capa gold. Crea el agente en Genie → New, agrega las dos metric views y usa Genie Code para escribir las instrucciones.",
          """
Escribe las instrucciones para un Genie Agent "Analítica de Gestión Humana" que usa mv_gestion_humana:
- Contexto del negocio (centro de servicios compartidos, empresas cliente, monedas).
- Reglas: responder en español, nunca sumar monedas distintas, no mostrar datos de personas individuales.
- Definiciones de rotación, ausentismo y costo de nómina.
- 5 preguntas de ejemplo con su SQL esperado para usar como benchmarks, por ejemplo
  "¿Cuál fue la rotación de Cementos Andinos en el tercer trimestre?".
""",
          "Instrucciones y 5 preguntas con SQL que pegas en Configure → Instructions y en Benchmarks del Genie Agent. Pruébalo con una pregunta del reporte de agosto.",
          [f"Genie Agents: {DOCS}/genie",
           "Corre los benchmarks: te dicen qué % de preguntas responde bien el agente antes de dárselo al área."]),
        S("Genera un dashboard AI/BI",
          "Crea un dashboard nuevo (Dashboards → Create) y pídele a Genie Code que lo construya completo.",
          """
Construye un dashboard de dos páginas:
Página 1 "Servicio": KPIs de casos, % ANS, % primer contacto y NPS; tendencia semanal de ANS por torre;
casos por canal; tabla de empresas con peor ANS. Filtros: torre, empresa y rango de fechas.
Página 2 "Gestión Humana": headcount y costo de nómina por empresa y mes (separado por moneda), rotación y
ausentismo por nivel. Usa las metric views mv_mesa_ayuda y mv_gestion_humana.
""",
          "Un dashboard de 2 páginas con filtros funcionando. La semana anómala de septiembre se ve en la tendencia.",
          [f"Dashboards AI/BI: {DOCS}/dashboards"]),
        S("AI Functions sobre el texto de los casos",
          "Los casos tienen texto libre. Saca información sin entrenar un modelo.",
          """
Sobre una muestra de 200 casos de fact_caso_mesa_ayuda de la torre TI, usa ai_analyze_sentiment
y ai_classify para clasificar la descripción en: Acceso y contraseñas, Hardware, Software y licencias,
Red y conectividad, Ciberseguridad. Compara la clasificación contra la columna categoria
(donde no es nula) y dame la precisión.
""",
          "Una consulta con AI Functions, la precisión de la clasificación (normalmente >85%) y casos urgentes con sentimiento negativo.",
          [f"AI Functions: {DOCS}/large-language-models/ai-functions",
           "Usa LIMIT: en Free Edition las AI Functions tienen cuota."],
          "Si ai_classify no está disponible o alcanza la cuota, pasa al siguiente paso."),
        REFLEXION,
    ],
    faq=[
        dict(question="No sé qué warehouse usar", answer="Free Edition trae un solo SQL warehouse serverless (2X-Small). Selecciónalo arriba a la derecha del SQL Editor."),
        dict(question="La metric view falla al crearse", answer="Pega el error en Genie Code con Diagnose Error. Lo más común es la indentación del YAML o una columna mal nombrada en el JOIN."),
    ],
)

# ---------------------------------------------------------------------------
# Track Ciencia de datos
# ---------------------------------------------------------------------------
ds = dict(
    id="ciencia-datos", title="Ciencia de datos", subtitle="Pronóstico de demanda, rotación y facturas anómalas",
    description="Usa el agente de ciencia de datos de Genie Code: análisis exploratorio, clasificación automática de casos, pronóstico de demanda de la mesa de ayuda, modelo de riesgo de rotación con MLflow y Unity Catalog, y detección de facturas anómalas.",
    icon="🧠", color="#8E44AD", estimatedMinutes=110,
    steps=[
        S("Análisis exploratorio con el agente",
          "Crea un notebook nuevo, abre Genie Code en modo Agent y pídele un análisis exploratorio completo sin decirle qué graficar.",
          """
Haz un análisis exploratorio de workspace.summa.fact_caso_mesa_ayuda: distribución por torre, canal y
prioridad; estacionalidad por día de la semana y hora; relación entre horas de resolución, ANS y NPS;
y calidad de datos (nulos, valores raros). Termina con 5 hallazgos de negocio para el líder de la mesa.
""",
          "Un notebook con gráficas, la semana anómala de TI en septiembre, el 40% de casos sin categoría y la relación entre ANS incumplido y NPS bajo.",
          [f"Modo agente (incluye ciencia de datos): {DOCS}/genie-code/agent-mode",
           "El agente decide qué celdas crear; pídele que explique cada gráfica en una línea."]),
        S("Clasifica los casos sin categoría",
          "El 40% de los casos llega sin categoría. Compara un modelo clásico contra AI Functions.",
          """
Entrena un clasificador de texto (TF-IDF + regresión logística con scikit-learn) que prediga categoria
a partir de descripcion y torre, usando los casos que sí tienen categoría. Mide accuracy y F1 por clase
en un conjunto de prueba. Luego compara contra ai_classify en SQL sobre 200 casos del mismo conjunto.
Registra el experimento en MLflow y recomiéndame cuál usar en producción y por qué.
""",
          "Un experimento MLflow con métricas del modelo clásico (~95%) comparadas con ai_classify, y una recomendación sobre costo, latencia y mantenimiento.",
          [f"MLflow tracking: {DOCS}/mlflow/tracking",
           "Pide a Genie Code que use mlflow.sklearn.autolog()."]),
        S("Pronostica la demanda de la mesa de ayuda",
          "Para dimensionar el equipo de la mesa, pronostica el volumen semanal de casos por torre de diciembre a febrero.",
          """
Agrega fact_caso_mesa_ayuda a volumen semanal por torre. Pronostica las próximas 12 semanas por torre
con un modelo de series de tiempo (Prophet o statsmodels; si no está instalado, usa ai_forecast en SQL).
Excluye o trata la semana anómala de septiembre. Grafica histórico + pronóstico con intervalos y dime
cuántos agentes necesitaría TI si cada uno resuelve 45 casos por semana.
""",
          "Pronóstico con intervalos por torre y una estimación de capacidad para TI.",
          [f"ai_forecast: {DOCS}/sql/language-manual/functions/ai_forecast",
           "Pregunta por qué la semana anómala distorsiona el modelo y cómo tratarla."]),
        S("Modelo de riesgo de rotación",
          "¿Quiénes tienen más probabilidad de retirarse? Construye un modelo con nómina y datos del colaborador, cuidando la fuga de información.",
          """
Construye un dataset de entrenamiento a nivel colaborador: features calculadas con la nómina de
enero a junio 2026 (salario relativo a su nivel y empresa, horas extra promedio, días de incapacidad,
antigüedad, tipo de contrato, nivel, área) y target = se retiró entre julio y noviembre 2026.
Excluye cualquier dato posterior a junio en las features. Entrena un modelo de gradient boosting
(LightGBM o sklearn), regístralo en MLflow con métricas AUC y precision@10%, y muéstrame la importancia de variables.
""",
          "Un modelo registrado en MLflow con AUC y precision@10%, más la explicación de qué variables pesan. Lo importante es que Genie Code construya features sin fuga de información.",
          ["Pregunta a Genie Code: '¿hay fuga de información en mis features?'. Es la pregunta más importante de este paso.",
           "Excluye o trata las filas con salario nulo o negativo (son errores de calidad plantados)."]),
        S("Registra el modelo en Unity Catalog y haz batch scoring",
          "Lleva el mejor modelo a Unity Catalog con alias y genera la tabla de riesgo que usaría Gestión Humana.",
          """
Registra el mejor modelo de rotación en Unity Catalog como workspace.summa.modelo_riesgo_rotacion
con el alias "champion". Luego cárgalo por alias y genera workspace.summa.gold_riesgo_rotacion con
colaborador_id, empresa_id, area, nivel, probabilidad_retiro y segmento_riesgo (Alto/Medio/Bajo) para
los colaboradores activos. No incluyas nombres ni documento.
""",
          "Un modelo versionado en Catalog Explorer con alias champion y una tabla gold de riesgo sin PII.",
          [f"Modelos en Unity Catalog: {DOCS}/machine-learning/manage-model-lifecycle"]),
        S("Detecta facturas anómalas",
          "Abastecimiento quiere encontrar facturas raras antes de pagarlas. Usa un enfoque no supervisado.",
          """
Sobre fact_factura_proveedor unida con fact_orden_compra, construye features como: diferencia % contra la
orden, días entre emisión y pago, facturas del mismo proveedor y número, monto contra el histórico del
proveedor. Entrena un Isolation Forest y lista las 50 facturas más anómalas con una explicación de por qué.
¿Cuántas de las duplicadas o sobrefacturadas encontró?
""",
          "Un ranking de facturas anómalas donde aparecen las duplicadas, las sobrefacturadas y las pagadas antes de emitirse.",
          ["Compara contra reglas simples: a veces una regla SQL gana a un modelo. Pregúntale a Genie Code cuándo conviene cada uno."]),
        S("(Opcional) Sirve el modelo",
          "Si te sobra tiempo, publica el modelo de rotación como endpoint de Model Serving.",
          """
Crea un endpoint de Model Serving serverless para workspace.summa.modelo_riesgo_rotacion@champion,
con escalado a cero, y muéstrame cómo invocarlo con un ejemplo de colaborador en JSON.
""",
          "Un endpoint (o el JSON de configuración) y un ejemplo de invocación.",
          [f"Model Serving: {DOCS}/machine-learning/model-serving"],
          "Free Edition limita la cantidad de endpoints y algunos modelos. Si no se puede crear, quédate con el batch scoring."),
        REFLEXION,
    ],
    faq=[
        dict(question="No está instalada la librería X", answer="En serverless instala con %pip install <libreria> en una celda y luego dbutils.library.restartPython()."),
        dict(question="El entrenamiento es lento", answer="Pide a Genie Code que use una muestra o menos iteraciones. El cómputo de Free Edition es limitado."),
    ],
)

# ---------------------------------------------------------------------------
# Track Gobierno y calidad
# ---------------------------------------------------------------------------
gob = dict(
    id="gobierno-calidad", title="Gobierno y calidad", subtitle="DQX, datos sensibles y acceso por empresa cliente",
    description="Perfilamiento y reglas de calidad con DQX (el framework que ya usa el equipo), scorecard de calidad, clasificación de datos sensibles, máscaras de columna, filtros de fila por empresa cliente (cada cliente ve solo lo suyo) y linaje.",
    icon="🛡️", color="#1B3139", estimatedMinutes=110,
    steps=[
        S("Perfila las tablas con DQX",
          "Crea un notebook nuevo. Instala DQX y pide a Genie Code que perfile las tablas y proponga reglas automáticamente.",
          """
Instala databricks-labs-dqx en este notebook serverless. Usa DQProfiler para perfilar dim_proveedor,
dim_colaborador y fact_nomina de workspace.summa, y DQGenerator para generar reglas candidatas.
Muéstrame las reglas generadas en YAML y explícame cuáles tienen sentido de negocio y cuáles no.
""",
          "Perfiles por columna y reglas candidatas en YAML (not null, rangos, valores permitidos), con criterio de negocio sobre cuáles dejar.",
          ["Después de %pip install corre dbutils.library.restartPython().",
           "DQX: https://databrickslabs.github.io/dqx/"]),
        S("Reglas de calidad para proveedores",
          "Antes de pagarle a un proveedor hay que estar seguro de que está bien registrado. Escribe las reglas como metadata (YAML) para que el área las mantenga.",
          """
Define reglas DQX en YAML para workspace.summa.dim_proveedor:
- nit y razon_social no nulos (error).
- El dígito de verificación debe ser válido según el algoritmo DIAN (usa una regla sql_expression o una
  función SQL workspace.summa.fn_dv_nit; créala si no existe) (error).
- nit único (error).
- Si estado = 'Activo', debida_diligencia debe ser 'Aprobada' (error).
- correo_contacto con formato válido (warning).
Aplica las reglas con apply_checks_by_metadata_and_split y guarda las válidas en silver_proveedor y las
inválidas en silver_proveedor_cuarentena. Dame el conteo por regla.
""",
          "~40 DV inválidos, 15 NIT duplicados (30 filas) y 60 proveedores activos sin debida diligencia aprobada en cuarentena, con el detalle de la regla que falló.",
          ["Pregunta la diferencia entre criticality error y warning en DQX y cómo se refleja en la tabla de cuarentena."]),
        S("Reglas para colaboradores y nómina",
          "La precisión de nómina es un indicador clave del servicio. Mídelo con reglas.",
          """
Crea reglas DQX para dim_colaborador y fact_nomina:
- dim_colaborador: numero_documento único por tipo_documento; fecha_nacimiento no futura y edad entre 16 y 80;
  correo válido; salario_base > 0; si fecha_retiro no es nula, estado debe ser 'Retirado'.
- fact_nomina: neto_pagado = devengado_total - deducciones_total (tolerancia 1); llave única
  (colaborador_id, periodo); devengado_total > 0.
Aplica las reglas y calcula la precisión de nómina (% de registros que pasan) por empresa y periodo.
¿Qué empresa y periodo tienen un problema de carga?
""",
          "Conteo de errores por regla en colaboradores y una precisión de nómina por empresa y periodo donde una combinación salta a la vista.",
          ["Piensa qué regla detectaría que una nómina se cargó dos veces."]),
        S("Scorecard de calidad",
          "Consolida los resultados en una tabla que un líder entienda.",
          """
Construye workspace.summa.gold_dq_scorecard con: fecha_ejecucion, tabla, regla, criticidad, registros_evaluados,
registros_fallidos y pct_cumplimiento, a partir de los resultados de DQX de los pasos anteriores.
Después créame una consulta para un dashboard con el semáforo por tabla (verde ≥ 99%, amarillo ≥ 95%, rojo < 95%).
""",
          "Una tabla scorecard histórica y una consulta semáforo lista para un dashboard AI/BI.",
          ["Si quieres, pídele a Genie Code que cree un dashboard de una página sobre el scorecard."]),
        S("Clasifica y documenta datos sensibles",
          "Antes de proteger, hay que saber qué es sensible. Usa Genie Code y los tags de Unity Catalog.",
          """
Revisa todas las columnas de workspace.summa y clasifícalas como PII directa, PII indirecta, financiera
sensible o no sensible. Genera las sentencias ALTER TABLE ... ALTER COLUMN ... SET TAGS ('clasificacion' = '...')
y COMMENT ON COLUMN con una descripción en español para dim_colaborador y dim_proveedor. Ejecútalas.
""",
          "Tags visibles en Catalog Explorer (numero_documento, correo, telefono, fecha_nacimiento, salario_base y cuenta_bancaria como sensibles) y comentarios de columna.",
          [f"Tags en Unity Catalog: {DOCS}/database-objects/tags",
           "En Catalog Explorer prueba también 'AI generate' para la descripción de la tabla."]),
        S("Enmascara columnas sensibles",
          "El salario y el documento no deberían verse completos salvo para quien los necesita.",
          """
Crea funciones de máscara en workspace.summa:
- fn_mask_documento: deja solo los últimos 4 dígitos.
- fn_mask_salario: devuelve NULL salvo que el usuario esté en la tabla workspace.summa.seg_usuarios_nomina.
- fn_mask_cuenta: deja los últimos 4 dígitos.
Aplícalas como column masks en dim_colaborador y dim_proveedor. Crea seg_usuarios_nomina vacía y
muéstrame la consulta antes y después de agregarme a esa tabla.
""",
          "Máscaras aplicadas: ves el documento enmascarado y el salario en NULL hasta que te agregas a la tabla de usuarios de nómina.",
          [f"Filtros de fila y máscaras de columna: {DOCS}/tables/row-and-column-filters",
           "En Free Edition no hay grupos de cuenta. Por eso usamos una tabla de control con current_user(); en producción usarías is_account_group_member()."]),
        S("Filtro de fila por empresa cliente",
          "En un centro de servicios compartidos cada empresa cliente solo debe ver sus datos. Implementa ese aislamiento con un row filter.",
          """
Crea workspace.summa.seg_acceso_empresa(usuario STRING, empresa_id STRING) y una función de row filter
fn_filtro_empresa(empresa_id) que permita ver la fila solo si current_user() tiene esa empresa asignada
(o si tiene empresa_id = '*'). Aplica el filtro a fact_nomina, fact_caso_mesa_ayuda y fact_factura_proveedor.
Asígname solo EMP04 y muéstrame cuántas filas veo antes y después. Luego asígname '*'.
""",
          "Con EMP04 asignada solo ves Energía del Valle en las 3 tablas. Con '*' ves todo. Esto demuestra la gobernanza multi-cliente.",
          ["Pregunta a Genie Code cómo se haría con ABAC (políticas sobre tags) para no repetir el filtro tabla por tabla.",
           f"ABAC: {DOCS}/data-governance/unity-catalog/abac"]),
        S("Linaje e impacto",
          "¿Qué se rompe si cambia fact_nomina? Revisa el linaje y documenta el impacto.",
          """
Abre en Catalog Explorer la pestaña Lineage de workspace.summa.fact_nomina. Luego pídeme una consulta a
system.access.table_lineage (si está disponible) o al information_schema que liste todas las tablas y vistas
que dependen de fact_nomina, y redacta una nota de impacto para el dueño de los datos.
""",
          "El grafo de linaje hacia la metric view, el scorecard y las tablas gold, más una nota de impacto en español.",
          [f"Linaje: {DOCS}/data-governance/unity-catalog/data-lineage"]),
        S("Agenda la calidad como Job",
          "La calidad no es un ejercicio de una vez. Prográmala.",
          """
Convierte las reglas DQX de proveedores y nómina en un notebook parametrizado (tabla, ruta del YAML)
y créame un Job "dq_diario_summa" que lo ejecute para las 3 tablas todos los días a las 5:00 a.m.
hora de Bogotá y actualice gold_dq_scorecard. Si alguna regla de criticidad error baja del 95%, el Job debe fallar.
""",
          "Un notebook parametrizado y la definición del Job con 3 tareas y su schedule.",
          [f"Jobs: {DOCS}/jobs"]),
        REFLEXION,
    ],
    faq=[
        dict(question="pip install de DQX falla", answer="Free Edition limita la salida a internet a dominios confiables; PyPI está permitido. Reintenta y, si persiste, pide ayuda al facilitador."),
        dict(question="Apliqué un row filter y ya no veo nada", answer="Revisa que tu correo esté en seg_acceso_empresa exactamente como lo devuelve SELECT current_user()."),
    ],
)

TRACKS = [arranque, ingenieria, bi, ds, gob]
for t in TRACKS:
    t["participantCount"] = 0
    for i, s in enumerate(t["steps"], 1):
        s["id"] = f"{t['id']}-step-{i}"
        s["stepNumber"] = i
    # orden de llaves igual al template
    t["steps"] = [{k: s[k] for k in ["id", "stepNumber", "title", "description", "prompt", "expectedOutput", "tips", "warningNote"]} for s in t["steps"]]

out = ROOT / "data" / "tracks.json"
out.write_text(json.dumps({"tracks": TRACKS}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"OK {out} — " + ", ".join(f"{t['title']} ({len(t['steps'])} pasos)" for t in TRACKS))
