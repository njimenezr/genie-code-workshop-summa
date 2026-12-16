# Databricks notebook source
# MAGIC %md
# MAGIC # Conciliación factura vs. orden de compra — v1 (legacy)
# MAGIC
# MAGIC Notebook heredado del equipo de cuentas por pagar. Corre todas las noches y "funciona", pero tarda mucho
# MAGIC y Finanzas dice que los totales no le cuadran. **No lo modifiques a mano: pídele a Genie Code que lo revise.**

# COMMAND ----------

import pandas as pd

# TODO: con todas las facturas no termina, por ahora solo procesamos 100 por noche
facturas = spark.table("workspace.summa.fact_factura_proveedor").limit(100).toPandas()
ordenes = spark.table("workspace.summa.fact_orden_compra").toPandas()

# COMMAND ----------

resultado = []
for i, f in facturas.iterrows():
    match = None
    for j, o in ordenes.iterrows():
        if f["orden_id"] == o["orden_id"]:
            match = o
            break
    if match is None:
        continue
    diferencia = f["valor_total"] - match["valor_total"]
    estado = "OK" if abs(diferencia) < 1000 else "DIFERENCIA"
    resultado.append({
        "factura_id": f["factura_id"],
        "orden_id": f["orden_id"],
        "empresa_id": f["empresa_id"],
        "valor_factura": f["valor_total"],
        "valor_orden": match["valor_total"],
        "diferencia": diferencia,
        "estado": estado,
    })

df = pd.DataFrame(resultado)

# COMMAND ----------

resumen = df.groupby("estado").agg(facturas=("factura_id", "count"), diferencia_total=("diferencia", "sum"))
display(resumen)

# COMMAND ----------

spark.createDataFrame(df).write.mode("overwrite").saveAsTable("workspace.summa.conciliacion_facturas_v1")
