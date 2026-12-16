# Context pack Summa — Workshop Genie Code

## Contexto
Trabajo en el equipo de datos de un centro de servicios compartidos que opera Finanzas, Gestión Humana,
Abastecimiento (Source-to-Pay) y TI para varias empresas cliente de un grupo empresarial en 6 países
(CO, PA, US, HN, DO, PE). Los datos del workshop son sintéticos y viven en `workspace.summa`.

## Tablas
- `dim_empresa_cliente`: empresas cliente, país, moneda y servicios contratados (separados por `;`).
- `dim_colaborador`: colaboradores de las empresas cliente. **Contiene PII** (numero_documento, correo, telefono, fecha_nacimiento, salario_base).
- `fact_nomina`: liquidación mensual por colaborador (periodo = primer día del mes). Montos en la moneda de la empresa.
- `dim_proveedor`: maestro de proveedores. NIT sin dígito de verificación + columna `digito_verificacion`. **cuenta_bancaria es sensible.**
- `fact_orden_compra`: órdenes de compra (`tipo_compra` = Catálogo / Fuera de catálogo).
- `fact_factura_proveedor`: facturas de proveedor ligadas a `orden_id`.
- `fact_caso_mesa_ayuda`: casos de mesa de ayuda (torres TI, Gestión Humana, Finanzas, Abastecimiento).
- Volume `/Volumes/workspace/summa/raw`: `facturas_electronicas/*.json` (JSON por línea) y `reportes_excel/*.csv`.

## Glosario
- **ANS**: acuerdo de nivel de servicio. Un caso cumple ANS si `horas_resolucion <= ans_horas_objetivo`.
- **Primer contacto**: caso resuelto en la primera interacción (`resuelto_primer_contacto`).
- **NPS**: % promotores (9–10) menos % detractores (0–6) sobre las respuestas no nulas.
- **Rotación mensual**: retiros del mes / headcount del mes.
- **Ausentismo**: días de incapacidad / (headcount × 30).
- **Precisión de nómina**: % de registros donde `neto_pagado = devengado_total - deducciones_total`.
- **O2C**: Order-to-Cash. **S2P**: Source-to-Pay. **Debida diligencia**: validación del proveedor antes de comprarle.
- **DV**: dígito de verificación del NIT según el algoritmo de la DIAN (pesos 3,7,13,17,19,23,29,37,41,43,47,53,59,67,71).

## Convenciones
- Responde y comenta el código en español.
- Usa Databricks SQL o PySpark sobre serverless. No uses pandas para tablas grandes.
- Nunca sumes montos de monedas distintas sin convertirlos o agrupar por `moneda`.
- Las tablas nuevas van en `workspace.summa` con prefijo de capa: `bronze_`, `silver_`, `gold_`.
- No muestres PII completa en resultados; enmascara documento y correo.
- Estamos en Databricks Free Edition: solo serverless, un SQL warehouse 2X-Small, un pipeline activo por tipo.
