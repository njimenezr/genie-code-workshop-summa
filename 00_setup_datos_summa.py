# Databricks notebook source
# MAGIC %md
# MAGIC # 00 · Setup de datos — Workshop Genie Code Summa
# MAGIC
# MAGIC Este notebook crea **tu propio set de datos sintético** de un centro de servicios compartidos
# MAGIC (Finanzas, Gestión Humana, Abastecimiento y TI) en tu workspace de **Databricks Free Edition**.
# MAGIC
# MAGIC | Qué crea | Dónde |
# MAGIC |---|---|
# MAGIC | 7 tablas (empresas cliente, colaboradores, nómina, proveedores, órdenes de compra, facturas, casos de mesa de ayuda) | `workspace.summa` |
# MAGIC | Volume con archivos crudos (facturas electrónicas JSON + reporte Excel de Gestión Humana en CSV) | `/Volumes/workspace/summa/raw` |
# MAGIC | Tus instrucciones de Genie Code (context pack Summa) | `/Users/<tu-correo>/.assistant_instructions.md` |
# MAGIC
# MAGIC **Cómo usarlo:** conecta el notebook a **Serverless** (arriba a la derecha) y haz clic en **Run all**. Tarda ~2–3 minutos.
# MAGIC
# MAGIC Es **idempotente**: si algo falla, vuelve a ejecutarlo.
# MAGIC
# MAGIC > Todos los datos son **100% sintéticos**. Las empresas, personas y proveedores son ficticios.
# MAGIC > Los datos traen problemas de calidad **a propósito** — encontrarlos es parte del workshop.

# COMMAND ----------

# En Free Edition deja los valores por defecto (workspace.summa): las guías del workshop los usan.
dbutils.widgets.text("catalogo", "workspace")
dbutils.widgets.text("schema", "summa")
dbutils.widgets.dropdown("copiar_instrucciones", "si", ["si", "no"])
CATALOG = dbutils.widgets.get("catalogo")
SCHEMA = dbutils.widgets.get("schema")
VOLUME = "raw"
SEED = 2026

# COMMAND ----------

# MAGIC %md
# MAGIC ## Generación (pandas + numpy)

# COMMAND ----------

import json
import string
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd

rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------------------
# Catálogos de referencia
# ---------------------------------------------------------------------------
EMPRESAS = [
    # empresa_id, nombre, industria, pais, moneda, colaboradores, servicios contratados
    ("EMP01", "Cementos Andinos S.A.", "Cemento", "CO", "COP", 620, "Finanzas;Gestión Humana;Abastecimiento;TI"),
    ("EMP02", "Cementos Andinos Panamá", "Cemento", "PA", "USD", 150, "Finanzas;Gestión Humana;Abastecimiento"),
    ("EMP03", "Andes Cement USA Inc.", "Cemento", "US", "USD", 210, "Finanzas;Gestión Humana;TI"),
    ("EMP04", "Energía del Valle S.A. E.S.P.", "Energía", "CO", "COP", 480, "Finanzas;Gestión Humana;Abastecimiento;TI"),
    ("EMP05", "Energía del Valle Centroamérica", "Energía", "HN", "USD", 130, "Finanzas;Gestión Humana"),
    ("EMP06", "Concesión Vial del Norte", "Infraestructura", "CO", "COP", 260, "Finanzas;Abastecimiento;TI"),
    ("EMP07", "Aeropuerto Central del Caribe", "Aviación", "DO", "USD", 240, "Finanzas;Gestión Humana;TI"),
    ("EMP08", "Inversiones Cordillera S.A.", "Inversiones", "CO", "COP", 90, "Finanzas;Gestión Humana;Abastecimiento;TI"),
    ("EMP09", "Conectividad Andina S.A.S.", "Telecomunicaciones", "CO", "COP", 180, "Gestión Humana;TI"),
    ("EMP10", "Aguas del Pacífico S.A.", "Agua", "PE", "PEN", 160, "Finanzas;Abastecimiento"),
    ("EMP11", "Reforestadora La Sierra", "Reforestación", "CO", "COP", 110, "Finanzas;Gestión Humana;Abastecimiento"),
    ("EMP12", "Fundación Puentes", "Impacto social", "CO", "COP", 60, "Finanzas;Gestión Humana"),
]

CIUDADES = {
    "CO": ["Medellín", "Bogotá", "Barranquilla", "Cartagena", "Cali", "Sabaneta", "Rionegro", "Santa Marta"],
    "PA": ["Ciudad de Panamá", "Colón", "David"],
    "US": ["Houston", "Miami", "Atlanta"],
    "HN": ["Tegucigalpa", "San Pedro Sula"],
    "DO": ["Santo Domingo", "Punta Cana", "Santiago de los Caballeros"],
    "PE": ["Lima", "Arequipa", "Trujillo"],
}

# Salario base mensual por nivel (en COP; otras monedas se convierten)
SALARIO_COP = {"Operativo": (1_750_000, 3_200_000), "Profesional": (3_500_000, 8_500_000),
               "Jefatura": (8_000_000, 16_000_000), "Gerencia": (16_000_000, 38_000_000)}
FX_DESDE_COP = {"COP": 1.0, "USD": 1 / 4100, "PEN": 1 / 1100}
PCT_NIVEL = {"Operativo": 0.55, "Profesional": 0.30, "Jefatura": 0.11, "Gerencia": 0.04}

AREAS_CARGOS = {
    "Operaciones": ["Operario de planta", "Técnico de mantenimiento", "Supervisor de turno", "Ingeniero de procesos"],
    "Finanzas": ["Analista contable", "Analista de tesorería", "Analista de impuestos", "Contador"],
    "Comercial": ["Ejecutivo comercial", "Analista de mercadeo", "Coordinador de ventas"],
    "Gestión Humana": ["Analista de nómina", "Analista de selección", "Generalista de GH"],
    "Tecnología": ["Ingeniero de datos", "Analista de soporte", "Arquitecto cloud", "Analista de ciberseguridad"],
    "Abastecimiento": ["Comprador", "Analista de proveedores", "Analista de cuentas por pagar"],
    "Jurídica": ["Abogado", "Analista de cumplimiento"],
}

NOMBRES_F = ["María", "Laura", "Valentina", "Daniela", "Camila", "Sara", "Juliana", "Natalia", "Paula", "Alejandra",
             "Carolina", "Manuela", "Isabel", "Ana", "Luisa", "Mariana", "Catalina", "Sofía", "Andrea", "Diana"]
NOMBRES_M = ["Juan", "Santiago", "Andrés", "Felipe", "Carlos", "Sebastián", "Mateo", "Alejandro", "David", "Daniel",
             "Esteban", "Camilo", "Jorge", "Luis", "Nicolás", "Julián", "Diego", "Ricardo", "Simón", "Tomás"]
APELLIDOS = ["Restrepo", "Gómez", "Giraldo", "Hoyos", "Ramírez", "Jaramillo", "Arango", "Mejía", "Zapata", "Vélez",
             "Ochoa", "Londoño", "Correa", "Cardona", "Uribe", "Montoya", "Echeverri", "Posada", "Henao", "Álvarez",
             "Muñoz", "Rodríguez", "Martínez", "López", "García", "Castaño", "Toro", "Builes", "Sierra", "Quintero"]

CATEGORIAS_PROV = ["Materiales de construcción", "Servicios TI", "Logística y transporte", "Mantenimiento industrial",
                   "Consultoría", "Energía y combustibles", "Papelería y oficina", "Seguridad y vigilancia",
                   "Alimentación", "Equipos y repuestos"]

MESES = pd.date_range("2026-01-01", "2026-11-01", freq="MS")


def dv_nit(nit: str) -> int:
    """Dígito de verificación DIAN para un NIT colombiano."""
    pesos = [3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71]
    s = sum(int(d) * pesos[i] for i, d in enumerate(reversed(nit)))
    r = s % 11
    return r if r in (0, 1) else 11 - r


def choice(arr, n, p=None):
    return rng.choice(np.array(arr, dtype=object), size=n, p=p)


# ---------------------------------------------------------------------------
# dim_empresa_cliente
# ---------------------------------------------------------------------------
emp_rows = []
for i, (eid, nombre, ind, pais, mon, n, serv) in enumerate(EMPRESAS):
    nit = str(800_100_000 + i * 7_919 + int(rng.integers(0, 999)))
    emp_rows.append(dict(
        empresa_id=eid, nombre=nombre, nit=f"{nit}-{dv_nit(nit)}", industria=ind, pais=pais, moneda=mon,
        servicios_contratados=serv,
        fecha_inicio_servicio=date(2015 + int(rng.integers(0, 9)), int(rng.integers(1, 13)), 1),
        colaboradores_objetivo=n,
    ))
dim_empresa = pd.DataFrame(emp_rows)
EMP = {r["empresa_id"]: r for r in emp_rows}

# ---------------------------------------------------------------------------
# dim_colaborador
# ---------------------------------------------------------------------------
col_rows = []
cid = 0
for eid, nombre, ind, pais, mon, n, serv in EMPRESAS:
    n_total = int(n * 1.18)  # incluye retirados en el año
    for _ in range(n_total):
        cid += 1
        genero = "F" if rng.random() < 0.46 else "M"
        nom = rng.choice(NOMBRES_F if genero == "F" else NOMBRES_M)
        ap1, ap2 = rng.choice(APELLIDOS, 2)
        nivel = rng.choice(list(PCT_NIVEL), p=list(PCT_NIVEL.values()))
        area = rng.choice(list(AREAS_CARGOS))
        cargo = rng.choice(AREAS_CARGOS[area])
        if nivel == "Jefatura":
            cargo = f"Jefe de {area}"
        elif nivel == "Gerencia":
            cargo = f"Gerente de {area}"
        lo, hi = SALARIO_COP[nivel]
        sal = rng.uniform(lo, hi) * FX_DESDE_COP[mon]
        sal = round(sal, -3) if mon == "COP" else round(sal, 0)
        ingreso = date(2026, 1, 1) - timedelta(days=int(rng.integers(30, 365 * 18)))
        retiro, motivo = None, None
        # ~15% se retira durante 2026 (rotación); más rotación en Operativo
        p_ret = 0.20 if nivel == "Operativo" else 0.10
        if rng.random() < p_ret:
            retiro = date(2026, 1, 1) + timedelta(days=int(rng.integers(10, 330)))
            motivo = rng.choice(["Renuncia voluntaria", "Terminación de contrato", "Mutuo acuerdo",
                                 "Pensión", "Despido con justa causa"], p=[0.52, 0.22, 0.12, 0.06, 0.08])
        # Ingresos del año (reemplazos)
        if rng.random() < 0.10:
            ingreso = date(2026, 1, 1) + timedelta(days=int(rng.integers(0, 300)))
        nacimiento = date(1966, 1, 1) + timedelta(days=int(rng.integers(0, 365 * 38)))
        tipo_doc = "CC" if pais == "CO" else ("PAS" if pais == "US" else "DNI")
        doc = str(int(rng.integers(10_000_000, 1_299_999_999))) if pais == "CO" else str(int(rng.integers(10_000_000, 99_999_999)))
        user = f"{nom}.{ap1}".lower()
        user = user.translate(str.maketrans("áéíóúñ", "aeioun"))
        col_rows.append(dict(
            colaborador_id=f"COL{cid:05d}", tipo_documento=tipo_doc, numero_documento=doc,
            nombres=nom, apellidos=f"{ap1} {ap2}", correo=f"{user}{cid % 97}@{eid.lower()}.example.com",
            telefono=f"+57 3{int(rng.integers(0, 2))}{int(rng.integers(0, 10))} {int(rng.integers(1000000, 9999999))}",
            fecha_nacimiento=nacimiento, genero=genero, empresa_id=eid, pais=pais,
            ciudad=rng.choice(CIUDADES[pais]), area=area, cargo=cargo, nivel=nivel,
            tipo_contrato=rng.choice(["Indefinido", "Término fijo", "Aprendizaje", "Obra o labor"], p=[0.68, 0.2, 0.05, 0.07]),
            fecha_ingreso=ingreso, fecha_retiro=retiro, motivo_retiro=motivo,
            salario_base=float(sal), moneda=mon,
            estado="Retirado" if retiro else "Activo",
        ))
dim_col = pd.DataFrame(col_rows)

# --- Defectos plantados en dim_colaborador ---
idx = dim_col.index.to_numpy()
# 30 documentos duplicados (misma persona creada dos veces en empresas distintas)
dup_src = rng.choice(idx, 30, replace=False)
dup_dst = rng.choice(np.setdiff1d(idx, dup_src), 30, replace=False)
dim_col.loc[dup_dst, "numero_documento"] = dim_col.loc[dup_src, "numero_documento"].to_numpy()
dim_col.loc[dup_dst, "tipo_documento"] = dim_col.loc[dup_src, "tipo_documento"].to_numpy()
# 25 fechas de nacimiento futuras
dim_col.loc[rng.choice(idx, 25, replace=False), "fecha_nacimiento"] = date(2031, 5, 17)
# 40 correos nulos + 20 malformados
dim_col.loc[rng.choice(idx, 40, replace=False), "correo"] = None
bad = rng.choice(idx, 20, replace=False)
dim_col.loc[bad, "correo"] = dim_col.loc[bad, "correo"].str.replace("@", " at ", regex=False)
# 15 salarios nulos o negativos
bad = rng.choice(idx, 15, replace=False)
dim_col.loc[bad[:8], "salario_base"] = None
dim_col.loc[bad[8:], "salario_base"] = -dim_col.loc[bad[8:], "salario_base"].abs()
# 12 "Activo" con fecha de retiro (estado inconsistente)
ret_idx = dim_col.index[dim_col["fecha_retiro"].notna()].to_numpy()
dim_col.loc[rng.choice(ret_idx, 12, replace=False), "estado"] = "Activo"

# ---------------------------------------------------------------------------
# fact_nomina (liquidación mensual, ene–nov 2026)
# ---------------------------------------------------------------------------
c = dim_col.copy()
c["sal"] = c["salario_base"].fillna(0)
nom_parts = []
for periodo in MESES:
    fin_mes = (periodo + pd.offsets.MonthEnd(0)).date()
    ini = periodo.date()
    vigentes = c[(c["fecha_ingreso"] <= fin_mes) & (c["fecha_retiro"].isna() | (c["fecha_retiro"] >= ini))]
    n = len(vigentes)
    he_horas = np.where(vigentes["nivel"].isin(["Operativo", "Profesional"]), rng.poisson(6, n), 0)
    valor_hora = vigentes["sal"].to_numpy() / 230
    valor_he = np.round(he_horas * valor_hora * 1.25, 0)
    bonif = np.where(rng.random(n) < (0.25 if periodo.month in (6, 11) else 0.05),
                     np.round(vigentes["sal"].to_numpy() * rng.uniform(0.1, 0.5, n), 0), 0)
    # Ausentismo: incapacidades (estacional: pico en abril–mayo por temporada de lluvias)
    p_inc = 0.07 + (0.04 if periodo.month in (4, 5) else 0)
    dias_inc = np.where(rng.random(n) < p_inc, rng.integers(1, 12, n), 0)
    dias_vac = np.where(rng.random(n) < (0.18 if periodo.month in (1, 7, 12) else 0.06), rng.integers(3, 15, n), 0)
    devengado = vigentes["sal"].to_numpy() + valor_he + bonif
    salud = np.round(devengado * 0.04, 0)
    pension = np.round(devengado * 0.04, 0)
    otras = np.where(rng.random(n) < 0.3, np.round(devengado * rng.uniform(0.01, 0.08, n), 0), 0)
    ded = salud + pension + otras
    nom_parts.append(pd.DataFrame(dict(
        periodo=ini, colaborador_id=vigentes["colaborador_id"].to_numpy(), empresa_id=vigentes["empresa_id"].to_numpy(),
        pais=vigentes["pais"].to_numpy(), moneda=vigentes["moneda"].to_numpy(),
        salario_base=vigentes["sal"].to_numpy(), horas_extra=he_horas, valor_horas_extra=valor_he,
        bonificaciones=bonif, devengado_total=devengado, aporte_salud=salud, aporte_pension=pension,
        otras_deducciones=otras, deducciones_total=ded, neto_pagado=devengado - ded,
        dias_incapacidad=dias_inc, dias_vacaciones=dias_vac,
        fecha_pago=(periodo + pd.offsets.MonthEnd(0)).date(),
    )))
fact_nom = pd.concat(nom_parts, ignore_index=True)
fact_nom_limpia = fact_nom.copy()  # base para el "reporte Excel" (sin el defecto de carga duplicada)

# --- Defectos plantados en fact_nomina ---
# Carga duplicada: EMP04 (Energía del Valle), periodo 2026-08, se cargó dos veces
dup = fact_nom[(fact_nom["empresa_id"] == "EMP04") & (fact_nom["periodo"] == date(2026, 8, 1))]
fact_nom = pd.concat([fact_nom, dup], ignore_index=True)
# 14 registros donde neto != devengado - deducciones (error de cálculo)
bad = rng.choice(fact_nom.index.to_numpy(), 14, replace=False)
fact_nom.loc[bad, "neto_pagado"] = fact_nom.loc[bad, "neto_pagado"] * 1.35
fact_nom.insert(0, "nomina_id", [f"NOM{i:07d}" for i in range(1, len(fact_nom) + 1)])

# ---------------------------------------------------------------------------
# dim_proveedor
# ---------------------------------------------------------------------------
N_PROV = 1500
prefijos = ["Suministros", "Servicios", "Inversiones", "Distribuidora", "Comercializadora", "Ingeniería",
            "Soluciones", "Grupo", "Logística", "Tecnología", "Construcciones", "Transportes"]
sufijos = ["del Valle", "Antioquia", "Andina", "del Caribe", "Integral", "Global", "Express", "Industrial",
           "Pacífico", "Total", "Colombia", "Latam", "Norte", "Sur", "Central"]
prov_rows = []
for i in range(1, N_PROV + 1):
    pais = rng.choice(["CO", "PA", "US", "PE", "HN", "DO"], p=[0.78, 0.06, 0.06, 0.04, 0.03, 0.03])
    nit = str(900_000_000 + int(rng.integers(0, 99_999_999)))
    dd = rng.choice(["Aprobada", "Pendiente", "Vencida", "Rechazada"], p=[0.82, 0.08, 0.07, 0.03])
    estado = "Activo" if dd == "Aprobada" else rng.choice(["Inactivo", "Bloqueado", "En registro"])
    registro = date(2016, 1, 1) + timedelta(days=int(rng.integers(0, 3800)))
    prov_rows.append(dict(
        proveedor_id=f"PRV{i:05d}", nit=nit, digito_verificacion=dv_nit(nit),
        razon_social=f"{rng.choice(prefijos)} {rng.choice(sufijos)} {rng.choice(['S.A.S.', 'S.A.', 'Ltda.', 'Inc.'])}",
        categoria=rng.choice(CATEGORIAS_PROV), pais=pais, estado=estado, debida_diligencia=dd,
        fecha_debida_diligencia=registro + timedelta(days=int(rng.integers(0, 900))),
        fecha_registro=registro,
        correo_contacto=f"facturacion{i}@proveedor{i}.example.com",
        banco=rng.choice(["Banco Andino", "Banco del Pacífico", "Banco Cordillera", "Banco Popular del Valle"]),
        cuenta_bancaria=str(int(rng.integers(10**9, 10**10 - 1))),
    ))
dim_prov = pd.DataFrame(prov_rows)
# --- Defectos plantados en dim_proveedor ---
pidx = dim_prov.index.to_numpy()
# 40 NIT con dígito de verificación inválido
bad = rng.choice(pidx, 40, replace=False)
dim_prov.loc[bad, "digito_verificacion"] = (dim_prov.loc[bad, "digito_verificacion"] + rng.integers(1, 9, 40)) % 10
# 60 proveedores "Activo" con debida diligencia Vencida/Rechazada/nula
bad = rng.choice(pidx[dim_prov["estado"] == "Activo"], 60, replace=False)
dim_prov.loc[bad[:25], "debida_diligencia"] = "Vencida"
dim_prov.loc[bad[25:40], "debida_diligencia"] = "Rechazada"
dim_prov.loc[bad[40:], "debida_diligencia"] = None
# 15 NIT duplicados (mismo proveedor registrado dos veces)
src = rng.choice(pidx, 15, replace=False)
dst = rng.choice(np.setdiff1d(pidx, src), 15, replace=False)
dim_prov.loc[dst, ["nit", "digito_verificacion"]] = dim_prov.loc[src, ["nit", "digito_verificacion"]].to_numpy()

# ---------------------------------------------------------------------------
# fact_orden_compra
# ---------------------------------------------------------------------------
N_OC = 20_000
activos = dim_prov[dim_prov["estado"] == "Activo"]
emp_abast = [e for e in EMPRESAS if "Abastecimiento" in e[6]]
emp_ids = [e[0] for e in emp_abast]
emp_w = np.array([e[5] for e in emp_abast], dtype=float)
emp_w /= emp_w.sum()
prov_sel = activos.sample(N_OC, replace=True, random_state=SEED).reset_index(drop=True)
oc_emp = choice(emp_ids, N_OC, p=emp_w)
oc_fecha = [date(2026, 1, 2) + timedelta(days=int(d)) for d in rng.integers(0, 330, N_OC)]
tipo = choice(["Catálogo", "Fuera de catálogo"], N_OC, p=[0.76, 0.24])
cantidad = rng.integers(1, 200, N_OC)
vu_cop = np.round(rng.lognormal(11.5, 1.1, N_OC), -2)
moneda_oc = np.array([EMP[e]["moneda"] for e in oc_emp])
fx = np.array([FX_DESDE_COP[m] for m in moneda_oc])
vu = np.where(moneda_oc == "COP", vu_cop, np.round(vu_cop * fx, 2))
DESC = {
    "Materiales de construcción": ["Cemento gris tipo UG x 50 kg", "Acero de refuerzo 1/2\"", "Agregado triturado m3"],
    "Servicios TI": ["Licencias Microsoft 365 E3", "Soporte técnico en sitio", "Servicio cloud mensual"],
    "Logística y transporte": ["Flete terrestre Medellín-Bogotá", "Transporte de personal", "Almacenamiento mensual"],
    "Mantenimiento industrial": ["Mantenimiento preventivo horno", "Repuestos banda transportadora", "Lubricantes industriales"],
    "Consultoría": ["Consultoría tributaria", "Auditoría SOX", "Asesoría en transformación digital"],
    "Energía y combustibles": ["ACPM galón", "Gas natural m3", "Energía eléctrica kWh"],
    "Papelería y oficina": ["Resma papel carta", "Tóner impresora", "Mobiliario de oficina"],
    "Seguridad y vigilancia": ["Servicio de vigilancia 24h", "Monitoreo CCTV", "Control de acceso"],
    "Alimentación": ["Servicio de casino", "Refrigerios eventos", "Dotación cafetería"],
    "Equipos y repuestos": ["Portátil corporativo", "Repuesto motor eléctrico", "Herramienta neumática"],
}
fact_oc = pd.DataFrame(dict(
    orden_id=[f"OC{i:07d}" for i in range(1, N_OC + 1)],
    empresa_id=oc_emp, proveedor_id=prov_sel["proveedor_id"], fecha_orden=oc_fecha,
    tipo_compra=tipo, categoria=prov_sel["categoria"],
    descripcion=[rng.choice(DESC[c_]) for c_ in prov_sel["categoria"]],
    cantidad=cantidad, valor_unitario=vu, valor_total=np.round(cantidad * vu, 2), moneda=moneda_oc,
    estado=choice(["Aprobada", "Recibida", "Cerrada", "Anulada"], N_OC, p=[0.12, 0.18, 0.66, 0.04]),
    comprador_id=choice(dim_col[dim_col["area"] == "Abastecimiento"]["colaborador_id"].tolist(), N_OC),
))

# ---------------------------------------------------------------------------
# fact_factura_proveedor
# ---------------------------------------------------------------------------
oc_fact = fact_oc[fact_oc["estado"].isin(["Recibida", "Cerrada"])].reset_index(drop=True)
n = len(oc_fact)
emision = [f + timedelta(days=int(d)) for f, d in zip(oc_fact["fecha_orden"], rng.integers(1, 25, n))]
recepcion = [e + timedelta(days=int(d)) for e, d in zip(emision, rng.integers(0, 6, n))]
venc = [e + timedelta(days=int(rng.choice([30, 45, 60]))) for e in emision]
bruto = oc_fact["valor_total"].to_numpy() * rng.uniform(0.995, 1.005, n)
iva = np.round(bruto * 0.19, 2)
ret = np.round(bruto * choice([0.0, 0.025, 0.04, 0.11], n, p=[0.3, 0.4, 0.2, 0.1]).astype(float), 2)
estado_f = choice(["Pagada", "Pendiente", "En revisión", "Rechazada"], n, p=[0.78, 0.12, 0.07, 0.03])
pago = [v - timedelta(days=int(d)) if s == "Pagada" else None
        for v, d, s in zip(venc, rng.integers(-10, 20, n), estado_f)]
fact_fac = pd.DataFrame(dict(
    numero_factura=[f"FE-{int(x)}" for x in rng.integers(10000, 999999, n)],
    proveedor_id=oc_fact["proveedor_id"], empresa_id=oc_fact["empresa_id"], orden_id=oc_fact["orden_id"],
    fecha_emision=emision, fecha_recepcion=recepcion, fecha_vencimiento=venc, fecha_pago=pago,
    valor_bruto=np.round(bruto, 2), iva=iva, retencion=ret, valor_total=np.round(bruto + iva - ret, 2),
    moneda=oc_fact["moneda"], estado=estado_f,
))
# --- Defectos plantados en fact_factura_proveedor ---
fidx = fact_fac.index.to_numpy()
# 80 facturas cuyo valor difiere >5% de la orden de compra
bad = rng.choice(fidx, 80, replace=False)
fact_fac.loc[bad, "valor_bruto"] = np.round(fact_fac.loc[bad, "valor_bruto"] * rng.uniform(1.08, 1.6, 80), 2)
fact_fac.loc[bad, "iva"] = np.round(fact_fac.loc[bad, "valor_bruto"] * 0.19, 2)
fact_fac.loc[bad, "valor_total"] = fact_fac.loc[bad, "valor_bruto"] + fact_fac.loc[bad, "iva"] - fact_fac.loc[bad, "retencion"]
# 50 facturas sin orden de compra
fact_fac.loc[rng.choice(fidx, 50, replace=False), "orden_id"] = None
# 30 facturas pagadas antes de emitirse
paid = fidx[fact_fac["estado"] == "Pagada"]
bad = rng.choice(paid, 30, replace=False)
fact_fac.loc[bad, "fecha_pago"] = [e - timedelta(days=int(d)) for e, d in zip(fact_fac.loc[bad, "fecha_emision"], rng.integers(3, 40, 30))]
# 120 facturas duplicadas (mismo proveedor + mismo número, recibidas dos veces; 70 de ellas pagadas dos veces)
dups = fact_fac.loc[rng.choice(fidx, 120, replace=False)].copy()
dups["fecha_recepcion"] = [r + timedelta(days=int(d)) for r, d in zip(dups["fecha_recepcion"], rng.integers(2, 20, 120))]
dups["estado"] = ["Pagada"] * 70 + ["Pendiente"] * 50
dups["fecha_pago"] = [v for v in dups["fecha_vencimiento"]][:70] + [None] * 50
fact_fac = pd.concat([fact_fac, dups], ignore_index=True)
fact_fac = fact_fac.sample(frac=1, random_state=SEED).reset_index(drop=True)
fact_fac.insert(0, "factura_id", [f"FAC{i:07d}" for i in range(1, len(fact_fac) + 1)])

# ---------------------------------------------------------------------------
# fact_caso_mesa_ayuda
# ---------------------------------------------------------------------------
PLANTILLAS = {
    ("TI", "Acceso y contraseñas"): ["No puedo ingresar a mi correo, me dice que la contraseña expiró",
                                      "Se me bloqueó el usuario de SAP después de varios intentos",
                                      "Necesito restablecer el MFA porque cambié de celular"],
    ("TI", "Hardware"): ["El portátil no prende desde esta mañana", "La pantalla del equipo parpadea",
                         "Necesito un cargador nuevo, el mío se dañó"],
    ("TI", "Software y licencias"): ["Requiero licencia de Power BI Pro", "No me abre Excel, sale error al iniciar",
                                     "Solicito instalación de Python y VS Code en mi equipo"],
    ("TI", "Red y conectividad"): ["No hay internet en la sede de Rionegro", "La VPN se desconecta cada 10 minutos",
                                   "El wifi de la sala de juntas no funciona"],
    ("TI", "Ciberseguridad"): ["Recibí un correo sospechoso pidiendo mis credenciales",
                               "Creo que hice clic en un enlace de phishing", "Reporte de USB desconocida en el equipo"],
    ("Gestión Humana", "Nómina"): ["No me pagaron las horas extra de octubre", "El desprendible de nómina tiene un descuento que no reconozco",
                                   "Me consignaron menos de lo esperado este mes"],
    ("Gestión Humana", "Certificados"): ["Necesito un certificado laboral para el banco", "Solicito certificado de ingresos y retenciones",
                                         "Requiero constancia de vacaciones disfrutadas"],
    ("Gestión Humana", "Vacaciones e incapacidades"): ["Quiero radicar una incapacidad de 5 días", "¿Cuántos días de vacaciones tengo pendientes?",
                                                       "La EPS no ha reconocido mi incapacidad"],
    ("Gestión Humana", "Beneficios"): ["¿Cómo accedo al auxilio educativo?", "Quiero inscribir a mi hijo en la póliza de salud",
                                       "No me aparece el beneficio de alimentación"],
    ("Finanzas", "Pagos a proveedores"): ["El proveedor reclama que la factura no ha sido pagada", "Solicito estado de pago de la factura FE-",
                                          "Pago duplicado a proveedor, favor revisar"],
    ("Finanzas", "Impuestos"): ["Duda sobre retención en la fuente aplicada", "Necesito el certificado de retención de ICA",
                                "Requerimiento de la DIAN pendiente de respuesta"],
    ("Abastecimiento", "Registro de proveedores"): ["Quiero registrar un proveedor nuevo", "El proveedor no puede actualizar sus datos bancarios",
                                                    "Debida diligencia del proveedor vencida, ¿qué hago?"],
    ("Abastecimiento", "Órdenes de compra"): ["Necesito crear una orden fuera de catálogo", "La orden de compra no ha sido aprobada",
                                              "Solicito anular una orden duplicada"],
}
PESO_TORRE = {"TI": 0.55, "Gestión Humana": 0.27, "Finanzas": 0.10, "Abastecimiento": 0.08}
claves = list(PLANTILLAS)
pesos = np.array([PESO_TORRE[k[0]] / sum(1 for kk in claves if kk[0] == k[0]) for k in claves])
pesos /= pesos.sum()
N_CASOS = 60_000
sel = rng.choice(len(claves), N_CASOS, p=pesos)
torre = np.array([claves[s][0] for s in sel], dtype=object)
cat = np.array([claves[s][1] for s in sel], dtype=object)
desc = np.array([str(rng.choice(PLANTILLAS[claves[s]])) for s in sel], dtype=object)
# Variación de texto para que la clasificación no sea trivial
sufijos_txt = ["", "", " Gracias.", " Es urgente por favor.", " Quedo atento.", " Ya lo reporté la semana pasada.",
               " Esto me pasa desde ayer.", " Mi jefe necesita esto hoy."]
desc = np.array([d + ("" if not d.endswith("FE-") else str(int(rng.integers(10000, 999999)))) + rng.choice(sufijos_txt) for d in desc], dtype=object)
apertura = pd.to_datetime("2026-01-02") + pd.to_timedelta(rng.integers(0, 333 * 24 * 60, N_CASOS), unit="m")
prioridad = choice(["P1", "P2", "P3", "P4"], N_CASOS, p=[0.04, 0.16, 0.5, 0.3])
ans_obj = np.select([prioridad == "P1", prioridad == "P2", prioridad == "P3"], [4, 8, 24], 48).astype(float)
horas = rng.gamma(2.0, ans_obj / 3.2)
# Anomalía: semana del 14 al 20 de sept 2026 la mesa de TI colapsa (migración de herramienta)
semana_mala = (torre == "TI") & (apertura >= "2026-09-14") & (apertura < "2026-09-21")
horas = np.where(semana_mala, horas * 3.4, horas)
canal = choice(["WhatsApp", "Portal Emma", "Correo", "Llamada", "Soporte en sitio"], N_CASOS, p=[0.38, 0.27, 0.18, 0.1, 0.07])
canal = np.where(semana_mala & (rng.random(N_CASOS) < 0.5), "WhatsApp", canal)
pc = rng.random(N_CASOS) < np.where(canal == "WhatsApp", 0.62, 0.45)
horas = np.where(pc, np.minimum(horas, 0.5), horas)
emp_ids_all = [e[0] for e in EMPRESAS]
emp_w_all = np.array([e[5] for e in EMPRESAS], dtype=float)
emp_w_all /= emp_w_all.sum()
caso_emp = choice(emp_ids_all, N_CASOS, p=emp_w_all)
col_by_emp = dim_col.groupby("empresa_id")["colaborador_id"].apply(list).to_dict()
solicitante = np.array([col_by_emp[e][int(rng.integers(0, len(col_by_emp[e])))] for e in caso_emp], dtype=object)
cumple = horas <= ans_obj
nps = np.where(rng.random(N_CASOS) < 0.35,
               np.clip(np.round(np.where(cumple, rng.normal(8.8, 1.2, N_CASOS), rng.normal(5.2, 2.2, N_CASOS))), 0, 10), np.nan)
cierre = apertura + pd.to_timedelta(horas, unit="h")
abiertos = rng.random(N_CASOS) < 0.02
fact_caso = pd.DataFrame(dict(
    caso_id=[f"CAS{i:07d}" for i in range(1, N_CASOS + 1)],
    torre=torre, categoria=cat, tipo=np.where(np.isin(cat, ["Hardware", "Red y conectividad", "Ciberseguridad"]), "Incidente", "Requerimiento"),
    canal=canal, prioridad=prioridad, empresa_id=caso_emp, solicitante_id=solicitante,
    descripcion=desc, fecha_apertura=apertura, fecha_cierre=pd.Series(cierre).where(~abiertos, pd.NaT),
    ans_horas_objetivo=ans_obj, horas_resolucion=np.where(abiertos, np.nan, np.round(horas, 2)),
    cumple_ans=pd.Series(cumple).where(~abiertos, None).astype(object),
    resuelto_primer_contacto=pc, nps=nps, estado=np.where(abiertos, "Abierto", "Cerrado"),
))
# 40% de los casos llegan sin categoría (el agente de la mesa no la registró)
fact_caso.loc[rng.random(N_CASOS) < 0.40, "categoria"] = None
fact_caso = fact_caso.sort_values("fecha_apertura").reset_index(drop=True)
fact_caso["caso_id"] = [f"CAS{i:07d}" for i in range(1, N_CASOS + 1)]

# ---------------------------------------------------------------------------
# Archivos crudos para el Volume
# ---------------------------------------------------------------------------
# 1) Facturas electrónicas de diciembre 2026 (JSON anidado, 1 archivo por día) — Track Ingeniería
emp_nit = {e["empresa_id"]: e["nit"] for e in emp_rows}
prov_map = dim_prov.set_index("proveedor_id")
raw_facturas = {}
oc_dic = fact_oc[fact_oc["estado"].isin(["Aprobada", "Recibida", "Cerrada"])].sample(1800, random_state=7)
for k, (_, oc) in enumerate(oc_dic.iterrows()):
    dia = 1 + k % 12
    p = prov_map.loc[oc["proveedor_id"]]
    bruto_ = round(float(oc["valor_total"]) * float(rng.uniform(0.99, 1.01)), 2)
    doc = {
        "cufe": "".join(rng.choice(list("abcdef0123456789"), 40)),
        "numero_factura": f"FE-{int(rng.integers(10000, 999999))}",
        "fecha_emision": f"2026-12-{dia:02d}T{int(rng.integers(7, 19)):02d}:{int(rng.integers(0, 60)):02d}:00",
        "emisor": {"nit": f"{p['nit']}-{p['digito_verificacion']}", "razon_social": p["razon_social"]},
        "receptor": {"nit": emp_nit[oc["empresa_id"]], "empresa_id": oc["empresa_id"]},
        "orden_compra": oc["orden_id"],
        "moneda": oc["moneda"],
        "detalle": [{"descripcion": oc["descripcion"], "cantidad": int(oc["cantidad"]),
                     "valor_unitario": float(oc["valor_unitario"])}],
        "totales": {"valor_bruto": bruto_, "iva": round(bruto_ * 0.19, 2), "valor_total": round(bruto_ * 1.19, 2)},
    }
    r = rng.random()
    if r < 0.02:
        doc["emisor"]["nit"] = None                                  # NIT faltante
    elif r < 0.04:
        doc["totales"]["valor_total"] = str(doc["totales"]["valor_total"]).replace(".", ",")  # número como texto
    elif r < 0.05:
        doc.pop("orden_compra")                                       # sin orden de compra
    raw_facturas.setdefault(dia, []).append(doc)

# 2) "Reporte Excel" de Gestión Humana — agosto 2026, construido a mano por el área (sobre datos limpios)
p_ago = date(2026, 8, 1)
n_ago = fact_nom_limpia[fact_nom_limpia["periodo"] == p_ago]
c_full = dim_col.set_index("colaborador_id")
rep = []
for eid, *_ in EMPRESAS:
    sub = n_ago[n_ago["empresa_id"] == eid]
    if sub.empty:
        continue
    cols = c_full.loc[sub["colaborador_id"]]
    retiros = cols["fecha_retiro"].apply(lambda d: d is not None and pd.notna(d) and d.year == 2026 and d.month == 8).sum()
    ingresos = cols["fecha_ingreso"].apply(lambda d: d.year == 2026 and d.month == 8).sum()
    hc = len(sub)
    rep.append({
        "Empresa": EMP[eid]["nombre"], "Pais": EMP[eid]["pais"], "Moneda": EMP[eid]["moneda"],
        "Headcount": hc, "Ingresos": int(ingresos), "Retiros": int(retiros),
        "Rotacion_%": round(100 * retiros / hc, 2),
        "Dias_incapacidad": int(sub["dias_incapacidad"].sum()),
        "Ausentismo_%": round(100 * sub["dias_incapacidad"].sum() / (hc * 30), 2),
        "Costo_nomina_devengado": int(round(float(sub["devengado_total"].sum()))),
        "Horas_extra": int(sub["horas_extra"].sum()),
    })
reporte_gh = pd.DataFrame(rep)

print("Generación en memoria OK:")
for nombre_, df_ in [("dim_empresa_cliente", dim_empresa), ("dim_colaborador", dim_col), ("fact_nomina", fact_nom),
                     ("dim_proveedor", dim_prov), ("fact_orden_compra", fact_oc), ("fact_factura_proveedor", fact_fac),
                     ("fact_caso_mesa_ayuda", fact_caso)]:
    print(f"  {nombre_:<24} {len(df_):>7,} filas")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Escritura en Unity Catalog

# COMMAND ----------

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA} COMMENT 'Workshop Genie Code Summa — datos sintéticos de un centro de servicios compartidos'")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMA}.{VOLUME} COMMENT 'Archivos crudos del workshop'")

def to_spark(pdf):
    pdf = pdf.copy()
    for col_ in pdf.columns:
        if pdf[col_].dtype == object:
            sample = pdf[col_].dropna()
            if len(sample) and isinstance(sample.iloc[0], date) and not isinstance(sample.iloc[0], datetime):
                pdf[col_] = pd.to_datetime(pdf[col_])  # se castea a DATE abajo
    return spark.createDataFrame(pdf)

DATE_COLS = {
    "dim_empresa_cliente": ["fecha_inicio_servicio"],
    "dim_colaborador": ["fecha_nacimiento", "fecha_ingreso", "fecha_retiro"],
    "fact_nomina": ["periodo", "fecha_pago"],
    "dim_proveedor": ["fecha_debida_diligencia", "fecha_registro"],
    "fact_orden_compra": ["fecha_orden"],
    "fact_factura_proveedor": ["fecha_emision", "fecha_recepcion", "fecha_vencimiento", "fecha_pago"],
    "fact_caso_mesa_ayuda": [],
}

TABLAS = {
    "dim_empresa_cliente": (dim_empresa, "Empresas cliente del centro de servicios compartidos (ficticias)"),
    "dim_colaborador": (dim_col, "Colaboradores de las empresas cliente. Contiene datos personales (PII)"),
    "fact_nomina": (fact_nom, "Liquidación de nómina mensual por colaborador, ene–nov 2026"),
    "dim_proveedor": (dim_prov, "Maestro de proveedores con estado de debida diligencia"),
    "fact_orden_compra": (fact_oc, "Órdenes de compra por catálogo y fuera de catálogo (Source-to-Pay)"),
    "fact_factura_proveedor": (fact_fac, "Facturas de proveedor recibidas y su estado de pago"),
    "fact_caso_mesa_ayuda": (fact_caso, "Casos de las mesas de ayuda de TI, Gestión Humana, Finanzas y Abastecimiento"),
}

from pyspark.sql import functions as F

for tabla, (pdf, comentario) in TABLAS.items():
    sdf = to_spark(pdf)
    for dc in DATE_COLS[tabla]:
        sdf = sdf.withColumn(dc, F.col(dc).cast("date"))
    if tabla == "fact_caso_mesa_ayuda":
        sdf = sdf.withColumn("cumple_ans", F.col("cumple_ans").cast("boolean"))
    full = f"{CATALOG}.{SCHEMA}.{tabla}"
    sdf.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(full)
    spark.sql(f"COMMENT ON TABLE {full} IS '{comentario}'")
    print(f"✅ {full:<45} {spark.table(full).count():>7,} filas")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Archivos crudos en el Volume

# COMMAND ----------

import os

base = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}"
os.makedirs(f"{base}/facturas_electronicas", exist_ok=True)
os.makedirs(f"{base}/reportes_excel", exist_ok=True)
for dia, docs in raw_facturas.items():
    with open(f"{base}/facturas_electronicas/facturas_2026-12-{dia:02d}.json", "w", encoding="utf-8") as fh:
        for d in docs:
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")
reporte_gh.to_csv(f"{base}/reportes_excel/reporte_gestion_humana_2026-08.csv", index=False, encoding="utf-8")
print(f"✅ {sum(len(v) for v in raw_facturas.values())} facturas electrónicas en {base}/facturas_electronicas/ ({len(raw_facturas)} archivos)")
print(f"✅ Reporte Excel de Gestión Humana en {base}/reportes_excel/reporte_gestion_humana_2026-08.csv")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Instrucciones de Genie Code (context pack Summa)
# MAGIC
# MAGIC Copia `context_pack/instrucciones_genie_code_summa.md` del repo a tu archivo de instrucciones de usuario
# MAGIC (`/Users/<tu-correo>/.assistant_instructions.md`). Así Genie Code conoce el glosario de Summa y las tablas del workshop.

# COMMAND ----------

try:
    if dbutils.widgets.get("copiar_instrucciones") != "si":
        raise RuntimeError("omitido por el widget copiar_instrucciones")
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.service.workspace import ImportFormat

    w = WorkspaceClient()
    me = w.current_user.me().user_name
    nb_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
    repo_root = "/Workspace" + nb_path.rsplit("/", 1)[0]
    with open(f"{repo_root}/context_pack/instrucciones_genie_code_summa.md", encoding="utf-8") as fh:
        contenido = fh.read()
    destino = f"/Users/{me}/.assistant_instructions.md"
    try:
        actual = w.workspace.download(destino).read().decode("utf-8")
    except Exception:
        actual = ""
    if "Context pack Summa" in actual:
        print(f"ℹ️ Tus instrucciones ya tenían el context pack Summa: {destino}")
    else:
        nuevo = (actual + "\n\n" if actual else "") + contenido
        w.workspace.upload(destino, nuevo.encode("utf-8"), format=ImportFormat.AUTO, overwrite=True)
        print(f"✅ Instrucciones de Genie Code actualizadas: {destino}")
except Exception as e:
    print(f"⚠️ No pude copiar las instrucciones automáticamente ({e}).")
    print("   Hazlo a mano: Genie Code → ⚙️ Settings → User instructions → pega el contenido de context_pack/instrucciones_genie_code_summa.md")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verificación final

# COMMAND ----------

display(spark.sql(f"""
  SELECT table_name, comment
  FROM {CATALOG}.information_schema.tables
  WHERE table_schema = '{SCHEMA}'
  ORDER BY table_name
"""))
print("🎉 Listo. Abre la guía del workshop y elige tu track.")
