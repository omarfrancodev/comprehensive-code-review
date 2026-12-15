# Example of a private review report

Use the [report contract](../../references/reporting/report-format.md) for the active record and omit inapplicable fields. This example contains placeholders for the reviewed scope and retained evidence.

```markdown
## [Code Review | Re-review | Complement Code Review] — [functional subject]

### Veredicto: **[translated allowed value]**

[specific reason].

- **Alcance:** [project] · [translated mode]
- **ID de revisión:** CR-[actual run_id]
- **Revisión anterior:** [previous report link and review ID, if applicable]
- **Versión:** [base] → [head/snapshot]
- **Destino:** [if applicable]
- **Responsable del MR/PR:** [verified account/name or No identificado; local label: Responsable]
- **Autores del cambio:** [verified accounts/display names or No identificados]
- **MR/PR:** [verified reference link; local label: Referencia]
- **Perfil:** [translated profile] — [observable reason]
- **Verificación:** [translated mode]
- **Descripción:** [status and concise result; local: No aplica; revisión local]

### Hallazgos

**Confirmados:** 🔴 P0: [count] · 🟠 P1: [count] · 🟡 P2: [count] · 🔵 P3: [count]

### [icon] [priority name] · [P0–P3] — [stable ID]

#### [display ordinal]. [specific title]

- **Ubicación:** [precise reference] · **Origen:** [translated origin]
- **Escenario:** [conditions → expected/actual failure]
- **Impacto:** [concrete consequence]
- **Evidencia:**
  - **[canonical check ID](#canonical-check-ID)** — Resultado en Validación.
    - [distinct observation beyond the check result]
  - **Inspección estática** — [decisive static source/flow without a check]
- **Corrección requerida:** [observable behavior]
- **Bloqueante:** [yes/no; reason when yes]

### Validación

- **[canonical check ID]**: [state and actual execution revision; reuse/rerun reason where applicable]
  - **Propósito:** [behavior, condition or hypothesis declared before execution]
  - **Resultado:** [observed output, skipped/blocked reason]
  - **Referencia de ejecución:** [actual safe source link]

- **Cobertura:**
  - [one inspected flow per item; material gaps appear under uncertainties]

### Matriz ABCDE

| Área | Estado | Evidencia o motivo | Hallazgos |
|---|---|---|---|
| A — Arquitectura y diseño | [state] | [decisive paths/checks or applicability/pending reason] | [IDs or —] |
| B — Comportamiento y negocio | [state] | [evidence/reason] | [IDs or —] |
| C — Contratos e integración | [state] | [evidence/reason] | [IDs or —] |
| D — Datos y persistencia | [state] | [evidence/reason] | [IDs or —] |
| E — Seguridad y operación | [state] | [evidence/reason] | [IDs or —] |
```
