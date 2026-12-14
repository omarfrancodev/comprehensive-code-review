# Guía de uso

## Peticiones de revisión

Invoca `comprehensive-code-review` desde un agente compatible. En entornos que lo admitan, puedes usar `$comprehensive-code-review`. Indica proyecto y alcance: cambios locales, rango, commit, MR/PR o un área concreta de código.

```text
Usa comprehensive-code-review para revisar los cambios actuales.
Reporta tus hallazgos sin modificar código ni publicar comentarios.

Usa comprehensive-code-review --profile standard para revisar los MR 995 y 997 del proyecto core.

Usa comprehensive-code-review --profile focused para volver a revisar este PR.
Conserva los IDs anteriores y comprueba las correcciones pendientes.

Usa comprehensive-code-review --profile deep --delivery full --output docs/revisiones para revisar estos commits.

Revisa este MR con comprehensive-code-review y entrega un resumen breve para otro agente.
```

Estas convenciones se escriben en la petición al agente; no son un CLI ejecutable de la skill ni opciones de `npx` o de los helpers:

| Convención | Efecto |
|---|---|
| `--profile focused\|standard\|deep\|extended` | Fija el perfil de revisión solicitado. |
| `--delivery full\|brief` | Solicita una entrega portable completa o breve. |
| `--output <raíz>` | Elige la raíz de esa entrega, si se solicita una modalidad. |

Las peticiones explícitas en español «perfil deep», «entrega completa» y «entrega breve» tienen el mismo efecto. Sin perfil, se mantiene la selección automática. Sin entrega solicitada, se conserva el archivo interno habitual. `--output` por sí solo no autoriza exportar ni cambia la raíz del archivo interno: el agente confirma la modalidad antes de entregar y continúa la revisión independiente de esa elección.

Revisar autoriza inspección y los recursos temporales necesarios dentro de los permisos disponibles. Modificar código del producto, commit, push, cambios remotos de descripción, publicación, aprobación y merge requieren su propia autorización. Las restricciones de solo lectura o de no ejecución se respetan y se reflejan en el resultado.

## Profundidad y perfiles

El perfil define la estrategia de descubrimiento y verificación; la modalidad de entrega solo define la presentación. El coordinador utiliza el contexto ya descubierto para decidir, sin otro agente de preevaluación. `economy` es alias de `focused` y `balanced` de `standard`: se normalizan al interpretar una petición y permanecen fijos si son explícitos. Los registros históricos conservan sus nombres y representación; los nuevos resultados usan los nombres canónicos.

| Perfil | Descubrimiento | Verificación |
|---|---|---|
| focused | Un revisor, que puede ser el coordinador. | Comprobación escéptica de candidatos y dudas materiales en la misma sesión. |
| standard | Un revisor, que puede ser el coordinador. | Verificador independiente para candidatos sustantivos o dudas materiales; se omite si no quedan y la cobertura es suficiente. |
| deep | Exactamente dos revisores independientes sobre flujos e invariantes; una tercera perspectiva necesaria exige extended. | Verificación independiente agrupada de candidatos e invariantes asignadas. |
| extended | Automático y explícito: tres a cinco descubridores independientes justificados. | Uno o dos lotes finales independientes: conjunto o partición de candidatos e invariantes. |

Un perfil explícito permanece fijo; no escala silenciosamente. En automático, focused requiere alcance acotado demostrado, requisitos claros, consumidores identificados y ausencia de incertidumbres materiales o gates independientes. Deep corresponde a mecanismos materiales observables, como cambios de autorización, transacciones, migraciones incompatibles, concurrencia o contratos entre consumidores desplegados por separado. Extended exige además tres a cinco asignaciones independientes necesarias que no puedan agruparse en las dos de deep sin omitir una perspectiva o gate requerido. Standard es la alternativa cuando no se demuestra elegibilidad para focused ni corresponde mayor profundidad.

El modo automático puede escalar con hechos nuevos, reutilizando contexto, checks y asignaciones válidas. El número de líneas, la urgencia, los nombres de tecnologías o las letras ABCDE no determinan el perfil. Los gates obligatorios siguen aplicándose y sus sesiones adicionales se identifican por separado. Sin delegación se declaran los pases en una sola sesión y sus limitaciones; la falta de una independencia exigida puede impedir un veredicto favorable. Consulta [profiles.md](../references/workflow/profiles.md).

Deep y extended concentran sus revisores en los flujos que requieren esa profundidad; otras partes conservan cobertura por un responsable existente. Cada brief declara áreas ABCDE, archivos/interfaces, preguntas/invariantes y evidencia esperada. Se agrupan áreas que comparten flujo y solo se separan por necesidades distintas demostradas. Consulta [reviewers.md](../references/execution/reviewers.md) y [worker-packets.md](../references/execution/worker-packets.md).

## Cobertura, hallazgos y veredictos

La matriz ABCDE del informe muestra **A** arquitectura y diseño, **B** comportamiento y negocio, **C** contratos e integración, **D** datos y persistencia y **E** seguridad y operación. Cada área queda Cubierta, Parcial, No evaluada o No aplica, con evidencia o motivo y referencias a los hallazgos. Cubierta significa inspeccionada y puede contener defectos. Un mismo hallazgo puede afectar varias áreas y conserva un solo bloque. No se añade puntuación global ni nivel de riesgo del cambio. Consulta [review-areas.md](../references/workflow/review-areas.md).

Los defectos confirmados se cuentan por P0, P1, P2 y P3, incluso cuando los conteos son cero. Las incertidumbres no aumentan esos conteos. Cada hallazgo identifica ubicación, escenario, impacto, evidencia y corrección requerida; prioridad, carácter bloqueante y origen se declaran por separado. La evidencia estática concluyente puede demostrar un defecto. Un check omitido, bloqueado o fallido por el entorno no equivale a una prueba aprobada ni demuestra por sí solo un defecto.

Los veredictos son **Aprobable**, **Aprobable con reservas**, **No aprobable** y **Evidencia insuficiente**. Un bloqueante confirmado lleva a No aprobable; sin bloqueantes, una limitación material, versión desactualizada o cobertura inadecuada lleva a Evidencia insuficiente. Las reservas corresponden a asuntos concretos no bloqueantes; no aceptan silenciosamente requisitos desconocidos. En MR/PR se comprueba también que la descripción refleje los cambios. Consulta [profiles.md](../references/workflow/profiles.md#verdict-decision) y [report-format.md](../references/reporting/report-format.md).

Cada revisión usa `CR-<run_id>`, los hallazgos `F001`, `F002`, etc. y los checks `C001`, `C002`, etc. Los IDs conservan su identidad al ordenar por prioridad o cambiar estado. El coordinador asigna los definitivos y mantiene el mapeo desde los candidatos. Los IDs históricos conocidos se preservan sin renombrar archivos ni comentarios publicados. Consulta [identifiers.md](../references/contracts/identifiers.md).

## Revisiones incrementales y aportaciones externas

Para continuar una revisión archivada, CCR verifica primero el registro exacto del mismo alcance. Una nota remota puede aportar contexto a una revisión nueva cuando el archivo previo no está disponible. Los finales 13 con `assessment` requieren un lector actualizado. [Admisión del seguimiento](../references/workflow/re-review.md) · [Compatibilidad del registro](../references/contracts/assessment.md).

Una re-review comprueba hallazgos y condiciones anteriores contra las entradas actuales. Un complemento añade un área o check acotado solicitado. Ambos crean un registro nuevo enlazado al anterior; no afirman haber revalidado partes ajenas al alcance actual.

Se conservan los IDs de la misma causa y se declara cada hallazgo previo como corregido, vigente, retirado o no reevaluado según la evidencia. Se revisan también consumidores y flujos afectados por la corrección. Los checks anteriores solo se reutilizan con entradas aplicables y motivo documentado; los cambios de versión, configuración o fixtures requieren refrescar las comprobaciones afectadas o justificar su vigencia. Si no se recupera una fuente anterior fiable, se declara la limitación sin inventar continuidad. Consulta [re-review.md](../references/workflow/re-review.md).

Las afirmaciones pertinentes de otros revisores se contrastan después del descubrimiento independiente y antes de la verificación agrupada. Se conserva su autor/herramienta, referencia y versión conocida, sin heredar automáticamente prioridad ni resolución. Las consultas al historial u otros MR/PR responden a preguntas concretas; no añaden otro barrido por defecto.

## Continuar o repetir una revisión

Si una petición puede corresponder a una revisión anterior del mismo MR/PR o alcance local, primero consulta candidatos con el helper `scripts artifacts lookup`. La consulta se limita al repositorio y a una referencia/target/snapshot estable; devuelve páginas de hasta 100, con cursor si hay más. No recorre otros repositorios, no lee las evidencias completas, no modifica archivos y no elige por fecha. Si el resultado indica `truncated`, la página no representa todos los candidatos.

Una revisión completa, íntegra y vigente puede mostrarse o repetirse; una interrumpida se inspecciona por su ruta exacta antes de decidir continuar, recuperar o reiniciar. `inspect` separa integridad, disponibilidad y vigencia de las entradas. Recuperar significa reanudar la operación durable exacta con sus bytes reservados; no reutilizarla con entradas nuevas. Si base, head, descripción, requisitos, plan, configuración o fuentes cambiaron, o su identidad/completitud es `unknown`, no se continúa como si el snapshot siguiera vigente: se conserva el origen y, si procede, se inicia una revisión vinculada. Una fuente ausente sin recibo de limpieza permanece `missing_unknown`; no se interpreta como limpia. `lookup` no elige por fecha y mostrar un reporte no inicia trabajo, publica ni limpia. Las decisiones y comandos seguros están en [recovery.md](../references/archive/recovery.md).

## Entrega portable

Solo una solicitud explícita de modalidad completa/full o breve/brief genera la entrega. Su origen es el resultado de la revisión; no abre otra revisión, cambia el perfil ni sustituye el archivo interno.

| Modalidad | Contenido |
|---|---|
| `full` / completa | `informe.md` y `review.json` portables. `contexto.md` es opcional y aporta únicamente datos adicionales relevantes. |
| `brief` / breve | `resumen.md` autocontenido, adecuado para consultar el resultado o transferirlo a otro agente. |

El resumen incluye ID de revisión, versión revisada, alcance, veredicto y motivo, conteos confirmados P0–P3, e ID, prioridad, ubicación, impacto y corrección de cada hallazgo. Resume los checks y los pendientes o limitaciones que condicionan el resultado. Conserva los datos necesarios para entenderlo sin abrir archivos internos; no inventa fuentes o checks.

Cuando hay contexto adicional relevante, `contexto.md` organiza **Supuestos y decisiones**, **Fuentes analizadas** —Spec, Plan u otras fuentes realmente utilizadas, con las secciones revisadas—, **Estado de implementación** con evidencia o IDs y **Pendientes**. Usa solo datos ya recopilados; no abre otro pase de inspección. Se incluyen solo apartados con datos disponibles; no se exige una Spec o un Plan inexistente ni se duplican el informe o los logs. Los conflictos entre fuentes y los límites de implementación observada se declaran; un build aprobado no prueba el cumplimiento de todos los requisitos. Sin contexto adicional, el archivo se omite.

La raíz predeterminada es `<checkout-persistente>/docs/ccr/reviews/`; el resultado queda en `<raíz>/<alcance>/<review-id>/`. El coordinador elige el checkout persistente del proyecto, nunca el worktree temporal ejecutor. Una raíz relativa de `--output` se resuelve respecto a ese checkout. El destino se comprueba dentro de los permisos disponibles y se informa su ubicación real.

La entrega contiene las proyecciones solicitadas y metadatos portables de identidad e integridad en `.ccr-delivery.json`. No copia `evidence/`, logs, reproducciones, cierre ni trazabilidad internos. Conserva ubicaciones de código relativas al repositorio y URLs verificadas útiles; omite rutas privadas y enlaces que dependan de evidencia no distribuida, sin inventar referencias. Exportar después del cierre conserva el archivo original inmutable y registra la entrega por separado, vinculada a su revisión. Los destinos existentes no se sobrescriben; una entrega distinta necesita otro destino explícito. Un fallo de entrega no elimina la revisión conservada.

La transferencia nueva usa full/brief. Los handoff históricos siguen intactos; las opciones legacy solo se usan si se solicita expresamente ese artefacto, según [handoff.md](../references/reporting/handoff.md). Pedir una entrega no autoriza corregir código ni publicar el resultado. El contrato canónico, las comprobaciones de portabilidad y el helper están en [delivery.md](../references/reporting/delivery.md).

## Archivo interno y ejecución

La raíz se elige una vez por revisión. Tiene prioridad una ubicación explícita para el archivo interno y después `CCR_ARTIFACTS_DIR`. Con selección automática, la skill prueba la escritura en `<home>/.comprehensive-code-review/reviews/` antes de reservar la revisión. Si falla, prueba `<checkout-principal>/.comprehensive-code-review/reviews/` en la misma ejecución y aplica una regla de exclusión dentro de la carpeta de artefactos. El archivo conserva la raíz elegida para el cierre y la recuperación. La preparación compacta guarda la raíz y el ID en un registro escribible del checkout principal, cuando existe. Los worktrees enlazados y los selectores automático, explícito y por variable de entorno comparten el registro de la misma operación. La raíz de un archivo compacto debe estar separada del directorio de coordinación. La preparación temporal queda vinculada a la operación antes de escribirse. Al reintentar, sus archivos se verifican y sincronizan antes de publicar. Si el compacto ya tiene fijado el destino local, se puede reintentar con esa misma ruta en `CCR_ARTIFACTS_DIR` y se vuelven a comprobar las exclusiones de Git. Si la publicación pudo haberse realizado y faltan tanto la etapa como su preparación temporal verificada, el reintento conserva el ID y espera que se recupere la ubicación fijada. Para continuar desde otro clon se necesita la preparación original y acceso a la ruta fijada. La consulta automática busca en ambas ubicaciones. `--output` selecciona el destino de una entrega explícita.

El layout es `<raíz>/<proyecto>-<id-repositorio>/<alcance>/<fecha>-<id-ejecucion>/`. Se usa exactamente el `run_dir` devuelto por el helper. Cada MR/PR tiene su propio registro, y una re-review crea otro enlazado. Los archivos históricos no se renombran ni migran por cambios de contrato.

| Artefacto | Propósito |
|---|---|
| `informe.md` | Informe legible desde el registro final. |
| `review.json` | Registro final completo, ligado a la versión y los IDs. |
| `cierre.json` | Identidad de ejecución, alcance, recursos registrados, integridad y limpieza observada. |
| `trazabilidad.jsonl` | Hitos compactos de alcance, perfil, asignaciones, checks, verificación, conservación y cierre. |
| `evidence/` | Evidencia seleccionada necesaria para reproducir o auditar el resultado. |
| `evidence/model-usage.json` | Registro privado opcional de una captura explícita o histórica. El flujo habitual conserva la identidad del harness sin requerir captura de modelo. |
| `measurements.json` | Contadores disponibles para una evaluación de coste solicitada. |

Antes de preparar otro run para el mismo alcance, el helper `lookup` lista candidatos de forma acotada. Para una revisión incompleta, `inspect` informa fase, integridad, fuentes, recursos y acciones posibles; en un run nativo íntegro añade disposición, fase, sucesor durable, limpieza y publicación observada. Recuperar o continuar requiere seleccionar el run exacto. Estos comandos no inician agentes ni checks. Consulta [recovery.md](../references/archive/recovery.md).

Tras registrar asignaciones, ejecutar `preflight --phase discovery` antes del primer dispatch; al construir el resultado, `retain` ejecuta el preflight antes de escribir. Para diagnosticar una retención, usar `preflight --phase retain` o `inspect --summary` con el contexto, el candidato y la evidencia seleccionada. Si falla solo una proyección `candidate.*` y las entradas capturadas siguen vigentes, se corrige el candidato del mismo run y se repite el preflight de retención, sin redescubrir ni verificar de nuevo. Entradas cambiadas o desconocidas y gates incompletos conservan el origen y requieren decidir una revisión vinculada. Un origen histórico o paquete HP no puede usarse como `--previous-run`; el lineage operativo exige una fuente nativa verificada schema 8/layout 2.

El cierre de los archivos nuevos distingue `prepared` (preparación), `processing` (trabajo iniciado), `retaining` (retención en curso), `closing` (cierre pendiente) y `complete` (cierre observado y verificado). Un hito real de descubrimiento, dispatch o resultado cambia automáticamente prepared a processing; la selección de perfil o planificación no lo hace. Processing no demuestra que un proceso siga vivo. Las escrituras pendientes impiden afirmar un estado validado hasta la recuperación. Los archivos históricos conservan sus estados y esquema. El perfil se selecciona y registra antes del trabajo. Los eventos no sustituyen `review.json` ni `informe.md`: se distingue el juicio del review, la retención y la limpieza. Un cierre completo requiere el gate de solo lectura `validate --require-complete`; ante fallo se conservan los recursos y se informa la fase pendiente.

La trazabilidad distingue ejecutor y registrador, procedencia observada o declarada y orden de registro frente a acciones paralelas. `occurred_at` usa un tiempo UTC observado; si el harness no lo expone, permanece null. `recorded_at` indica cuándo se guardó el evento. Sin occurred_at se usa el orden de registro como fallback explícito, sin inventar duraciones ni simultaneidad. El helper observa sus hitos lógicos y el runner opcional permite aprovechar los límites temporales de un run.json ya existente; no se activa el runner para conseguir tiempos. Las identidades no expuestas siguen desconocidas. Los vínculos entre eventos/hallazgos/checks son opcionales y explícitos, sin barridos automáticos de otros reviews. No registra cada búsqueda ni reconstruye eventos desconocidos. Los hashes comprueban integridad respecto al cierre conservado; no demuestran la verdad de un hallazgo. Consulta [lifecycle-trace.md](../references/archive/lifecycle-trace.md).

Las escrituras de builds, tests, instalaciones y reproducciones usan worktrees propios del proyecto, preferentemente su ubicación establecida, normalmente `.worktrees`. Las lecturas estáticas pueden usar objetos Git. Si no puede crearse el worktree, se declara bloqueada la validación; una copia en scratch necesita autorización explícita. Las dependencias, cachés compartidas y junctions son admisibles cuando son compatibles; ante conflictos se usan recursos propios del ejecutor afectado. La procedencia se conserva en el contexto/cierre existentes. Consulta [workspaces.md](../references/execution/workspaces.md).

La evidencia temporal vive en `evidence/` de una sesión propia registrada antes de usarla. Se selecciona explícitamente qué evidencia sobrevivirá; no se copian todas las salidas ni credenciales o datos ajenos. El archivo final y su evidencia necesaria se conservan y verifican antes de limpiar recursos propios. Un fallo de retención o validación conserva los temporales para recuperación. El cierre registra la limpieza observada o las rutas residuales; no borra recursos por sí mismo.

Una revisión cerrada es inmutable. Correcciones, otra revisión, publicación o entrega posterior usan una operación nueva vinculada. El archivo permanece hasta que se solicite eliminarlo; no hay caché automática entre revisiones ni retención automática que lo borre. La ubicación real se comunica al usuario y se omite del comentario público. Los comandos, gates, compatibilidad histórica y recuperación se documentan en [artifacts.md](../references/archive/artifacts.md).

## Comentarios públicos

Solo se publican con autorización explícita. Comparten el título, veredicto, ID, alcance, versión, hallazgos confirmados y validación del informe; incorporan la consistencia de la descripción y las incertidumbres pertinentes. Omiten la matriz ABCDE, selección de perfil, rutas del archivo interno y mecánica de los revisores.

El comentario lo produce `scripts comment prepare` a partir del registro conservado y el contexto público estructurado. Verificar el cuerpo outbound exacto antes de enviarlo; si una clasificación o detalle es incorrecto, corregir el contexto y volver a generar el borrador. No editar manualmente el texto renderizado después de verificarlo. `verify --remote` permite comparar CRLF con LF. Para un cuerpo leído de una nota de GitLab, añade `--remote-transport gitlab`. En borradores 4 se admite un único LF terminal ausente si el resto coincide. El recibo guarda los hashes del borrador y del cuerpo leído y las normalizaciones aplicadas. Inspecciona cualquier discrepancia antes de reintentar. Los datos privados del modelo/harness nunca se incluyen.

El responsable del MR/PR y los autores del cambio se declaran por separado usando fuentes verificadas. La asignación, creación del MR/PR y autoría de commits no son equivalentes. Los nombres o correos de Git no se convierten en menciones sin verificar su cuenta; las identidades no disponibles se declaran como no identificadas. Antes de publicar se comprueba la vigencia de código, descripción y atribución. Consulta [report-format.md](../references/reporting/report-format.md) y [publication.md](../references/reporting/publication.md).

## Organización de referencias

| Carpeta | Responsabilidad |
|---|---|
| `references/workflow/` | Alcance, perfiles, capacidades, lectura, seguimiento y ABCDE. |
| `references/execution/` | Revisores, packets, worktrees y ejecutores externos. |
| `references/contracts/` | Registro final e identificadores. |
| `references/archive/` | Persistencia, lookup, recuperación, cierre y trazabilidad. |
| `references/reporting/` | Informe, comentario, publicación y entrega. |
| `references/maintenance/` | Evaluaciones de eficacia y coste solicitadas. |

La agrupación facilita mantener las reglas; cada rol sigue consultando solo las referencias aplicables. No se cargan todos los archivos al comenzar una revisión.

## Helpers y validación

La lectura de instrucciones no requiere ejecutar helpers. Todos usan Python 3.10+ y biblioteca estándar. Los comandos comparten una sola entrada, invocable desde cualquier directorio con una copia completa de la skill:

```bash
python /ruta/skill/scripts --help
python /ruta/skill/scripts artifacts --help
```

La raíz lista las doce áreas sin cargar sus servicios. El [mapa de módulos](../scripts/README.md) identifica responsabilidades, efectos, contratos y pruebas. Consulta la [guía de migración](script-migration.md) para los equivalentes y la ruptura de imports. Las convenciones de la petición al agente no sustituyen los argumentos del CLI.

| Área | Propósito |
|---|---|
| `artifacts` | Preparar, registrar, conservar, validar y cerrar el archivo interno sin eliminar recursos; incluye preflight y lookup. |
| `contract` | Validar registros, asignar IDs y generar informes/comentarios en español. |
| `delivery` | Generar la entrega solicitada desde un resultado conservado. |
| `history` | Verificar, portar o mostrar paquetes históricos de consulta. |
| `metrics` | Registrar y agregar contadores suministrados para una evaluación explícita de coste. |
| `packets` | Validar y combinar candidatos y decisiones incrementales sin inventar conclusiones. |
| `recovery` | Diagnosticar y continuar la recuperación para un run explícito. |
| `runner` | Ejecutar un adaptador CLI previamente configurado; no selecciona ni configura el proveedor. |
| `workspace` | Preparar, inspeccionar y limpiar snapshots temporales con comprobaciones de propiedad; requiere Git. |
| `setup` | Construir entradas de perfil, contexto y eventos a partir de datos explícitos. |
| `checks` | Ejecutar un comando de check explícito y capturar recibo/logs sin shell. |
| `comment` | Preparar y verificar el borrador de comentario público; no lo publica. |

El helper de artifacts es obligatorio cuando puede ejecutarse dentro de los permisos disponibles. Una alternativa nativa por indisponibilidad comprueba el mismo contrato; un fallo de validación no justifica eludir el gate. Para entregar se usa el helper de delivery cuando puede ejecutarse, con alternativa nativa equivalente si está indisponible. Los demás helpers son opcionales. Un validador estructural no determina si un hallazgo es verdadero. Consulta [result-contract.md](../references/contracts/result-contract.md), [artifacts.md](../references/archive/artifacts.md) y [delivery.md](../references/reporting/delivery.md).

Desde una copia del código fuente:

```bash
python -B -m unittest discover -s tests -v
```

Las pruebas cubren contratos, helpers, cobertura ABCDE, compatibilidad, escenarios ejecutables y limpieza en repositorios temporales. Git es necesario para la integración; sin él se informa una omisión. Ejecuta las comprobaciones que escriben en espacios aislados.

Las mediciones se activan solo para una evaluación de coste solicitada: no se crean archivos de medición ni se buscan contadores en revisiones normales. Los contadores no disponibles permanecen desconocidos. No hay captura automática de tokens/créditos en Codex/Kiro, ni se ha medido un porcentaje de ahorro. Las pruebas mecánicas no son un benchmark de coste ni garantizan integridad del producto; consulta [measurements.md](../references/maintenance/measurements.md) y [evaluation.md](../references/maintenance/evaluation.md). La skill no selecciona modelos ni cambia su esfuerzo.

## Identidad del entorno de ejecución

`harness` conserva el nombre original. El cierre añade `harness_id` del [catálogo canónico](../references/archive/harness-catalog.json), su versión, fuente y diagnósticos. Por ejemplo, Claude Code Desktop tiene ID `claude-code-desktop`; `claude-code` conserva la familia con interfaz desconocida. No se deduce Desktop a partir del modelo ni del nombre genérico.

Puedes declarar en la solicitud: «Esta sesión usa Claude Code Desktop; prepara el archivo con harness_id claude-code-desktop y registra esta declaración como fuente». El coordinador pasa el ID y la fuente al helper al preparar el run y los reutiliza. Para ejecuciones recurrentes puedes configurar `CCR_HARNESS_ID` en ese perfil/sesión; evita configurarlo globalmente si Desktop y CLI comparten settings. Un ID explícito prevalece sobre esa configuración. Si no hay identidad inequívoca, se conserva el texto, ID null y un diagnóstico; la revisión de código continúa.

Consulta [artifacts.md](../references/archive/artifacts.md#harness-identity--resolve-once-at-preparation) para argumentos reales del helper, fuentes, conflictos y fallback nativo. Los archivos históricos permanecen intactos; el catálogo no los migra ni reinterpreta. Esto no activa mediciones ni sondeos adicionales.

El catálogo inicial contiene 52 identidades en 17 familias, incluidas variantes de Cursor, Windsurf, Gemini CLI, OpenCode, Cline, Roo Code, Continue, Aider, Antigravity, Augment/Auggie, OpenHands y Devin, además de los entornos originales. Es un catálogo de identidad, no una certificación de integración. Un entorno personalizado puede ejecutar la revisión aunque no esté listado: conserva su nombre con ID desconocido. Las reglas para añadir entradas están en artifacts.md; los nombres de modelos y el editor anfitrión por sí solos no identifican al harness.

## Delegación y publicación

Pedir CCR incluye las delegaciones del perfil elegido; no necesitas añadir «usa subagentes». Deep requiere exactamente dos descubridores independientes y un verificador final; extended requiere tres a cinco descubridores y uno o dos lotes finales particionados. Con pocos slots se ejecutan tandas. Una prohibición explícita o impedimento real permite ejecución degradada documentada, sin afirmar independencia ni inventar defectos del producto.

El informe privado/JSON conserva cumplimiento y limitaciones internas. El comentario público comunica solo comportamiento, evidencia y condiciones pendientes relevantes. Desde schema 8, las limitaciones tienen clasificación estructurada; republicar limitaciones de resultados históricos anteriores exige clasificación explícita vinculada a la fuente. Detalles de campos/CLI: [contrato del resultado](../references/contracts/result-contract.md), [retención](../references/archive/artifacts.md) y [publicación](../references/reporting/publication.md). No hay migración de reviews existentes ni compatibilidad asumida del visor independiente.

Los resultados nuevos usan schema 13: cada check declara si fue local, estático, CI externo o reutilizado y las asignaciones conservan la selección de perfil que las autorizó. Las validaciones locales ejecutadas enlazan el ejecutor registrado y su versión/snapshot; no se inventan ejecutores para lectura, CI o reuso. El coordinador retiene los archivos completos con `--expected-schema 13`; los contratos 1–12 siguen legibles sin migración. Los archivos completos usan archive schema 8/layout 2; los compactos usan su propio manifiesto versionado; archives 1–7 son incompatibles con las operaciones actuales y permanecen intactos. Trace y packet continúan en schema/version 1. Una entrega full conserva IDs, perfil e historial; brief conserva la identidad y resume el cumplimiento de ejecución, sin nombre del perfil ni historial ni vínculo a ese historial. Sus enlaces a reviews anteriores identifican esas revisiones, cuando existen; el historial de perfil se consulta en el archivo original o en full. Si una identidad estructural contiene una ruta privada, la entrega falla sin crear el destino ni alterar el archivo. El visor independiente debe admitir final schema 13 y archive schema 8/layout 2; su compatibilidad no se verifica en este repositorio.

### Propósito, evidencia y cobertura explícitos

Declarar purpose en la solicitud antes de ejecutar cada check: qué comportamiento, condición o hipótesis verifica. Copiarlo sin cambios del recibo 2 al ledger y final 11; evidence conserva el resultado observado. No repetir escenario/impacto del hallazgo en el propósito. Evidencias de hallazgos se agrupan por check_id real con enlace a Validación y deltas independientes; las estáticas conservan check_id=null. Cobertura se muestra como sublista en informe y comentario.

Completar las 27 dimensiones A01–D05/E01–E07 sin omisiones: estado, evidencia o motivo, materialidad y hallazgos. Una dimensión no aplicable tiene motivo explícito; una pendiente material conserva las reglas de evidencia insuficiente. El coordinador agrega las cinco áreas; las asignaciones no acreditan cobertura. Los workers mantienen packet 1 y usan IDs de dimensión en el texto existente. El ID de un check ligado a un recibo se asigna antes de capturarlo y no se renombra después.

Para preparar comentarios, suministrar --check-publication-context (incluye purpose en final 11) y --coverage-publication-context con digest y todos los índices de flows. El draft 2 se verifica contra un render fresco exacto; conservar un draft 1 obsoleto y prepararlo de nuevo desde el resultado vigente, sin repetir checks. La clasificación editorial debe preservar el objetivo real y describir flujos de producto. Finales 1–10 y recibos 1 no se migran ni se reejecutan para completar propósito.

## Comandos reconocibles y modelos de la revisión

Los comentarios y las entregas nuevas permiten reconocer el test, script o tarea original del proyecto mediante su comando saneado y recursos acreditados. Se conservan herramientas, filtros y rutas relativas; se ocultan prefijos del checkout y componentes/valores sensibles. La pertenencia se contrasta con las entradas fijadas y los bytes usados al ejecutar, no solo con el nombre o la ubicación del archivo. Una reproducción o test creado/modificado por CCR recibe una explicación concreta del caso y método, separada de su resultado, sin presentar su invocación como un recurso original.

Esta misma decisión se aplica a full, brief, comentario, handoff solicitado y JSON portable. El registro canónico y la evidencia privada siguen en el archive. Draft 3 verifica la vista contra las fuentes seleccionadas; el recibo de delivery 2 identifica project-resources-v1 y los digests aplicables. Las versiones históricas conservan su lectura.

El flujo habitual omite la captura del modelo, incluidos los registros de ausencia. El informe privado y la entrega local siguen leyendo los ledgers seleccionados en archivos anteriores o en una solicitud explícita. La identidad del harness y la procedencia del ejecutor siguen siendo datos distintos. Véase [el ejemplo de procedencia opcional](examples/check-disclosure-and-models.md).

La skill selecciona automáticamente artifact compacto o completo después de identificar alcance, perfil y obligaciones, con opción completa ante incertidumbre. Esto se aplica también a commits, rangos, módulos y scopes locales. Ambos conservan el resultado y la entrega `brief`/`full` es independiente. En un compacto, `bind-compact` puede guardar el registro en una sesión propia existente y `retain-compact --summary` devuelve la identidad y la ruta. El compacto sigue comprobándose con `validate --require-complete`. En el flujo completo, validar la retención antes de la limpieza y usar `artifacts finish` con la observación real de limpieza. Este comando cierra y valida el archivo con una lectura independiente. Consulta [artifacts](../references/archive/artifacts.md).
