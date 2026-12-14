# Changelog

Las fechas corresponden a la publicación en GitHub en America/Mexico_City. «Sin publicación registrada» identifica estados históricos sin una release en GitHub; no atribuye una fecha de publicación a su commit.

## unreleased

Cambios preparados para CCR 3.13.0.

### Added

#### Artefactos y contratos

- Clasificar los hallazgos de código confirmados por tipo de escenario y probabilidad cualitativa de que se dé el disparador. Mostrar la clasificación en los informes, comentarios y entregas, y verificar los resultados retenidos con su contrato histórico. [Notas de CCR 3.13.0](docs/releases/3.13.0.md)

## 3.12.0 — Pendiente de publicación

### Changed

#### Distribución y documentación

- Reducir el contexto inicial de la skill y cargar las referencias según la fase, el rol y la ruta de archivo. Separar la preparación y el cierre compactos y completos, los contratos históricos y el formato del comentario público. Conservar las comprobaciones de preflight, retención y cierre. [Medición y validación](docs/validation/2026-12-14-carga-selectiva-ccr.md)

### Removed

#### Harness e integraciones

- Retirar la captura opcional del modelo por participante. Se eliminan `setup model-usage`, `--model` en `runner` y `metrics`, y el resumen de modelos de los informes y entregas. Las consultas actuales omiten el anexo histórico. [Notas de compatibilidad](docs/releases/3.12.0.md)

## 3.11.0 — 2026-12-14

### Fixed

#### Artefactos y contratos

- Verificar la escritura antes de reservar una revisión y guardar los artefactos en el checkout principal en la misma ejecución si el destino global predeterminado es inaccesible. La búsqueda automática consulta ambas ubicaciones.

## 3.10.0 — 2026-12-11

### Changed

#### Perfiles y ejecución

- Evaluar la calidad del diseño en los flujos afectados según las reglas del repositorio. Registrar la evidencia de las decisiones de cobertura y tratar las sugerencias de diseño como consultivas.
- Dirigir los informes nuevos y la consolidación de paquetes a la cobertura agrupada del esquema 13. Las filas individuales quedan documentadas como formato histórico de los esquemas 11 y 12.

### Fixed

#### Reportes y entregas

- Aplicar un límite de profundidad a la lectura de evidencia JSON al preparar y verificar comentarios compactos. Conservar el diagnóstico cuando la evidencia necesaria supera el límite en Python 3.12 y 3.14.

## 3.9.0 — 2026-12-01

### Added

#### Reportes y entregas

- Preparar y verificar comentarios desde compactos cerrados de esquema 13 con `comment prepare --run-dir` y `comment verify --run-dir`. La preparación usa una sesión de publicación propia y admite compactos cuya sesión de captura ya se eliminó.

### Fixed

#### Reportes y entregas

- Reutilizar el fallback explicativo de entrega cuando el compacto carece de sidecar declarado y retenido. El comentario conserva el propósito y el resultado de cada check sin exponer comandos ni pruebas de reproducción. Un sidecar declarado ausente o inválido, una prueba directa ilegible o un sidecar retenido sin declarar bloquean el comentario.
- Conservar la evidencia verificada para sanear el comentario con o sin sidecar. La lectura auxiliar admite metadatos opacos con enteros grandes o anidamiento profundo. Si un JSON profundo puede aportar una lista `argv` en la raíz o la estructura de esta es ambigua, ambos comandos devuelven un diagnóstico.

## 3.8.0 — 2026-11-24

### Added

#### Artefactos y contratos

- Guardar el final compacto ligado en una sesión propia existente y emitir un recibo breve de su identidad, ruta y hash. El disclosure puede consumir el mismo archivo por referencia y hash. La retención compacta ofrece un resumen de salida y conserva el inventario validado en el manifiesto.
- Añadir `artifacts inspect --summary` para diagnosticar la fase pendiente y `artifacts finish` para cerrar con las observaciones existentes y validar el archivo final.

### Changed

#### Perfiles y ejecución

- Fijar el perfil mediante hechos del alcance y conservar las obligaciones de independencia cuando el harness no puede ejecutarlas. Los perfiles deep y extended requieren persistencia completa.

#### Artefactos y contratos

- Compartir los bytes seleccionados entre preflight y escritura de la retención completa. Generar el informe compacto a partir del registro ligado y releer el destino para validarlo.
- Verificar el archivo previo completo o compacto antes de preparar un seguimiento. Ligar el alcance del dictamen, las decisiones de resolución y las reaperturas a evidencia retenida. Conservar los IDs de causas publicadas, incluidos IDs históricos terminales reservados solo en lineage, y mostrar la deuda aceptada con sus condiciones en el informe y el comentario. Mantener la lectura histórica v1/v2 y derivar la incertidumbre acreditable al continuar con v3.
- Acreditar el disparador de cada hallazgo de código dentro del contrato revisado y cotejar la aplicabilidad de la cobertura con los hallazgos y checks antes de retener el resultado.
- Vincular las observaciones de la verificación independiente a IDs de dimensión y reconciliarlas con los checks antes de retener, también en revisiones sin hallazgos.

#### Harness e integraciones

- Retirar la captura de modelo del flujo habitual. Conservar la identidad del harness, la procedencia de la ejecución y la lectura de ledgers históricos o seleccionados explícitamente.

### Fixed

#### Ciclo de vida y recuperación

- Reintentar el cierre automático cuando una transición íntegra conserva el manifiesto anterior. Verificar las solicitudes de cierre contra la observación durable dentro del mismo bloqueo, antes de recuperar la traza o confirmar el manifiesto.
- Verificar toda la evidencia retenida antes de recuperar un reemplazo interrumpido. Reconstruir los bytes planeados y cotejar sus hashes también en archivos sin sidecar de divulgación. Recuperar interrupciones sucesivas cuando el registro previo autenticado acredita la transición.

#### Artefactos y contratos

- Conservar la lectura de resultados v3 preliminares y distinguir la procedencia de las autorizaciones heredadas mediante un v2 intermedio. Mantener las condiciones y la incertidumbre cuando la evidencia de origen sea incompleta.
- Exigir las copias exactas del antecedente inmediato y del precursor histórico cuando corresponda. Identificar la entrada y el archivo requeridos en el preflight y el resumen.
- Permitir la consolidación acreditada de hallazgos publicados mediante aliases directos al ID superviviente. Conservar los aliases heredados y las decisiones de deuda de cada miembro, con sus condiciones, evidencia y límites de reapertura. Al adoptar un alias v1, vincularlo a la autorización original sin inventar otra atribución. Retener el historial de autorizaciones caducadas para impedir su reutilización tras revisiones intermedias, conservando las deudas independientes de la misma nota.

#### Reportes y entregas

- Conservar decisiones distinguibles al redactar condiciones privadas para entregar el resultado completo o breve, mediante identidades separadas del texto visible y sin generar huellas del contenido oculto ni modificar el archivo retenido.
- Verificar notas observadas de GitLab con un LF final omitido en borradores 4. Registrar el hash del cuerpo observado y las normalizaciones aplicadas en la comprobación remota.

## 3.7.0 — 2026-11-08

### Added

#### Reportes y entregas

- Permitir contextos editoriales dispersos de hallazgos ligados al registro original y draft 4 con verificación de política, contexto y cuerpo, sin modificar artifacts cerrados completos o compactos.

### Fixed

#### Reportes y entregas

- Sanear las fuentes antes de escapar Markdown para conservar identificadores legítimos y frases narrativas con dos puntos; mantener la puntuación literal de las URLs en código sin aplicarles cierres de enlaces ni reglas de prosa.

#### Distribución y documentación

- Mantener acíclicas las dependencias entre disclosure y sus lectores históricos mediante primitivas compartidas, y completar su registro en el índice de módulos.

### Security

#### Reportes y entregas

- Ocultar copias de credenciales marcadas en la evidencia original, listas numeradas y código Markdown, incluidas claves codificadas y entidades HTML; excluir una clave del detector genérico sólo cuando la misma interpretación acredita su componente y valor completo.
- Reunir los valores sensibles del contexto de una entrega antes de proyectar sus secciones, archivos y detalle acreditado de checks, evitando copias entre campos sin modificar el archivo original.
- Rechazar identidades estructurales sensibles actuales o de revisiones previas antes de preparar una vista pública.

## 3.6.0 — 2026-11-03

### Added

#### Artefactos y contratos

- Introducir schema final 13 con decisiones de cobertura agrupadas y evidencia compartida, conservando las 27 dimensiones.
- Seleccionar automáticamente persistencia compacta o completa según los hechos observados; mantener la entrega breve o completa como decisión independiente.
- Añadir lectura, validación, entrega y promoción de artifacts compactos, conservando los contratos publicados.

### Fixed

#### Artefactos y contratos

- Comprobar los límites del registro, contenido y metadatos compactos antes de persistir la intención de publicación, conservando la reserva utilizable cuando se rechaza un exceso.
- Derivar la cobertura para reutilización de full13 desde sus grupos, conservando los gates de incertidumbre material y linaje ordinario de re-review.
- Vincular el final compacto a su reserva antes de construir sidecars mediante `artifacts bind-compact`, conservando el hash del registro completo y los anclajes iniciales.

#### Reportes y entregas

- Conservar endpoints HTTP, listas con comas o delimitadores Markdown y ubicaciones relativas del repositorio en las entregas 13.
- Generar la explicación segura de checks también al entregar full13 sin disclosure seleccionado, sin acreditar comandos o recursos desconocidos.

### Security

#### Reportes y entregas

- Ocultar copias de credenciales explícitas de comandos retenidos, incluidos scripts shell citados, anidados y con claves escapadas, aun sin prueba argv; no acreditar comandos ni modificar fuentes y rechazar identidades estructurales sensibles antes de exportar.
- Clasificar secretos y comandos completos sobre intervalos del texto original, incluidas copias codificadas solapadas y valores que cruzan miembros citados; ocultarlos antes de relativizar raíces, dividir URLs o transformar delimitadores, sin restaurar texto privado ni cambiar el redactor histórico.
- Conservar rutas HTTP y sus vecinos mediante contexto independiente en el texto original, incluso tras omitir el primer miembro. Mantener privados los nombres locales citados, Windows, UNC y `file:`, sus fragmentos URL y las rutas ambiguas, sin aceptar autoridad prestada por puntuación de filenames o por el recorte de la búsqueda.

## 3.5.0 — 2026-10-30

### Added

#### Artefactos y contratos

- Introducir final schema 12 y el sidecar de disclosure 1, conservando propósito, las 27 dimensiones y la forma de final 11; mantener congelados los contratos publicados 1–11.

#### Reportes y entregas

- Mostrar comandos y recursos originales acreditados mediante ocultación selectiva; explicar las comprobaciones creadas por CCR o de origen desconocido. Vincular draft público 3 y recibo de delivery 2 a las fuentes seleccionadas.

#### Harness e integraciones

- Capturar modelos configurados, observados o desconocidos por participante mediante setup y coordinación; conservar ledger privado 1 y su resumen en informe y delivery local, excluido de la proyección pública y sin backfill ni hook automático del proveedor.

### Changed

#### Perfiles y ejecución

- Fijar deep en dos descubridores y extended en tres a cinco, en selección automática o explícita. Permitir uno o dos lotes finales particionados en candidatos e invariantes después de todo el descubrimiento, con posible ejecución paralela.
- Agregar todas las verificaciones activas, incluidas las históricas, y vincular la frescura al despacho original, sin ampliar coverage.execution ni cambiar coverage.verification escalar.

#### Distribución y documentación

- Actualizar instrucciones, ejemplos y guías para final 12, disclosure y captura de modelos; distribuir la versión con ZIP verificable y preservar los bytes de evidencia histórica.

### Fixed

#### Perfiles y ejecución

- Rechazar el despacho final prematuro también cuando falta su resultado, manteniendo fallback y ejecución degradada coherentes.

#### Ciclo de vida y recuperación

- Recuperar cierres interrumpidos con review y sidecar como una transacción coherente, conservando los bytes seleccionados exactos y sus hashes autorizados.

#### Reportes y entregas

- Ocultar credenciales de headers y URLs en las seis vistas, incluidas grafías originales, HTML y porcentuales, fragmentos, userinfo y delimitadores URI completos. Conservar passwords antes de normalizaciones que eliminan controles o cambian componentes y mantener enlaces benignos y texto ajeno al secreto.
- Explicar wrappers cuyo ejecutable no está acreditado, sin presentarlos como un comando ordinario del proyecto.

#### Harness e integraciones

- Conservar el diagnóstico de modelos para reviewers homónimos de procesos y aceptar los ledgers válidos de setup dentro de sus límites originales.

Se mantienen archive 8/layout 2, trace 1, packet 1 y recibo de comandos 2; no hay migración ni backfill. El viewer externo no está certificado. Evidencia: [implementación](docs/validation/2026-10-28-profile-session-topology-implementation.md), [recheck final del PR](docs/validation/2026-10-30-pr34-f016-f017.md) y [preparación de publicación](docs/validation/2026-10-30-v3-5-0-release-validation.md).

## 3.4.0 — 2026-10-26

### Changed

#### Reportes y entregas

- Calibrar P0–P3 según consecuencias sustentadas y justificar la prioridad en el impacto de nuevos hallazgos confirmados; separar confirmación, origen y bloqueo, preservando final 11, propósito de checks y dimensiones. Incorporar ejemplos y evaluación sintética sin cuotas ni reclasificación de archivos históricos.

### Fixed

#### Artefactos y contratos

- Restaurar la respuesta baseline original en Git sin cambiar su hash declarado y comprobar los SHA-256 del inventario contra los archivos locales y los blobs del índice, evitando aceptar evidencias normalizadas antes de activar su preservación de bytes.

## 3.3.0 — 2026-10-26

### Added

#### Artefactos y contratos

- Exigir propósito por check en final 11 y conservarlo desde la captura en recibos 2; registrar las 27 dimensiones con evidencia o motivo y agregados coherentes, manteniendo contratos históricos y criterios de review.

### Changed

#### Reportes y entregas

- Presentar propósito y resultado separados, evidencias por origen/check y cobertura como sublistas en informe, comentario y entregas; conservar observaciones distintas sin repetir resultados.
- Vincular resúmenes públicos de propósito y cobertura a cada fuente mediante contextos editoriales y draft 2 verificable; preservar drafts 1 y prepararlos de nuevo desde resultados vigentes sin reejecución.

## 3.2.0 — 2026-10-26

### Added

#### Artefactos y contratos

- Capturar cambios efectivos de MR/PR por rutas, modos y contenido, con sidecars privados de materiales/contexto y límites explícitos; conservar los schemas actuales y los archivos históricos inmutables.
- Evaluar reutilización mediante `artifacts assess-reuse` y builders `setup changes`, `setup materials` y `setup reuse-context`; verificar fuentes, consumidores y selección histórica antes de ofrecer un resultado.

### Changed

#### Artefactos y contratos

- Acotar la clasificación auxiliar de blobs textuales a un prefijo y reutilizar lecturas por objeto dentro de cada captura; mantener hashes completos para binarios, symlinks y contexto, los descriptores existentes y la compatibilidad con revisiones anteriores.

### Fixed

#### Perfiles y ejecución

- Contrastar las expectativas de las pruebas con el contrato y revisar efectos adyacentes de correcciones, transiciones permitidas, compatibilidad y limpieza; conservar observaciones confirmadas no bloqueantes y limitaciones relevantes sin inventar mediciones.

#### Ciclo de vida y recuperación

- Iniciar automáticamente una revisión ordinaria cuando los cambios efectivos o sus insumos difieran o no pueda demostrarse equivalencia; ofrecer repetir/consultar solo ante equivalencia verificada, admitiendo merges vacíos y rebases equivalentes. La consulta explícita del último resultado y los gates exactos de recuperación mantienen su semántica.

#### Artefactos y contratos

- Acreditar la cobertura ordinaria heredada de un re-review mediante su cadena nativa explícita y la aplicabilidad completa de sus antecedentes, incluidos consumidores fuera del seguimiento; revalidar la prueba antes de ofrecer reutilización sin modificar archivos históricos.
- Delimitar los OID de commits y blobs en los diffs para que rutas locales con esos nombres no alteren una captura fijada.
- Exigir cobertura ordinaria completa y ausencia de gaps o limitaciones materiales para reutilizar un resultado, incluido un re-review; los findings confirmados y reservas no materiales conservan su semántica y los informes insuficientes siguen siendo consultables.
- Impedir lazy fetch y adquisición de objetos en las consultas Git de captura, contexto y comparación, incluso en partial clones; neutralizar `GIT_DIFF_OPTS` para preservar la identidad del descriptor.
- Obtener patches textuales por objetos exactos en transiciones archivo/directorio, conservando altas/bajas vacías, CR y marcadores de newline; contar las 64 fuentes sobre la selección indexada y mantener el contexto derivado dentro del presupuesto agregado de bytes.

## 3.1.0 — 2026-10-25

### Fixed

#### Perfiles y ejecución

- Exigir la identidad observada del ejecutor al registrar un despacho independiente nuevo y permitir una anotación respaldada por evidencia para corregir una omisión histórica sin repetir trabajo; resolver la fuente retenida y su fragmento antes de escribir la anotación, con replay idempotente mediante aliases planos o anidados seguros. Vincular el resultado y la frescura del verificador independiente al primer despacho proyectado de su identidad completa, posterior al último discovery; otro hito started no renueva un contexto anticipado. Conservar el inicio de etapa para verificación en la misma sesión.

#### Artefactos y contratos

- Usar la misma selección del índice de referencias al preparar, retener y volver a validar un run, conservando las entradas materiales originales aunque tengan alias e impidiendo que evidencia no capturada inicialmente certifique la identidad de la descripción.
- Rechazar índices JSON que no sean objetos y selecciones de más de 64 archivos o 64 MiB, incluido el índice, antes de aprobar preflight; compartir la autoridad de selección con el builder.
- Reutilizar al retener de nuevo los bytes del inventario hash-verificado del run exacto, sin exigir resuministrarlos ni leer archivos meramente presentes; conservar la prioridad y validación de candidatos explícitos también en preflight CLI.
- Conservar los hitos genéricos agent/unchanged de archivos históricos al registrar, retener, revalidar y cerrar, incluso con recovered o records locales; reservar el tipo explícito dispatch-identity para las recuperaciones nuevas, manteniendo el rechazo de anotaciones incompletas y la inmutabilidad de runs completos. El tipo se añade a trace schema 1 y requiere un helper actualizado para leer las anotaciones nuevas.

#### Workspaces y recursos

- Permitir volver a registrar recursos o contexto después de recuperar una identidad histórica, sin exigir reemitir el despacho ni reescribir su inicio. Validar enlaces y conflictos antes de reclamar recursos; conservar la admisión estricta de despachos nuevos y los gates de evidencia/fallback al retener.

## 3.0.0 — 2026-10-23

### Changed

- Unificar el acceso a los helpers como `python <ruta-de-la-skill>/scripts <área> ...` y retirar los 27 archivos `scripts/review_*.py`. Los imports Python con esos nombres también dejan de estar soportados; consulta la [guía de migración](docs/script-migration.md). Los datos de archivo y resultados conservan sus esquemas.
- Organizar los helpers en 73 módulos de `scripts/ccr`, con doce áreas de CLI, carga diferida y límites explícitos entre contratos, ejecución, archivo y reportes.

### Fixed

- Resolver explícitamente las rutas de scripts y fixtures en los procesos hijos de las pruebas de concurrencia, coordinación CLI y recuperación tras salida abrupta, sin depender de `PYTHONPATH`.

### Compatibilidad

- Esta versión mayor requiere migrar comandos e imports legacy. Se conservan archive 8/layout 2, final review schema 10, trace schema 1 y packet version 1; no se reescriben los archivos históricos.

## 2.14.0 — 2026-10-21

### Added

#### Ciclo de vida y recuperación

- Proyectar en `inspect` el estado operativo verificado y las opciones de recuperación exacta, reconstrucción del candidato, continuación, reinicio enlazado, historia y preservación.

#### Artefactos y contratos

- Capturar un índice privado de referencias e insumos materiales, con aliases explícitos y digests verificados para descripción, requisitos y evidencia seleccionada.
- Vincular los recibos de checks al argv literal, comando canónico, revisión, workspace del executor y hashes de logs; admitir argumentos con saltos de línea y tabuladores cuando coinciden con `shlex.join(argv)`.

#### Harness e integraciones

- Registrar de forma privada el modelo configurado y el observado por actividad cuando el harness expone esa metadata, conservando su ausencia como desconocida y sin probes adicionales.

### Changed

#### Perfiles y ejecución

- Exigir preflight de registro, discovery y retención para validar perfiles, asignaciones, planes y entradas antes del trabajo correspondiente.

#### Ciclo de vida y recuperación

- Orientar la reconstrucción de candidatos no retenidos en el mismo run cuando sus entradas siguen vigentes; conservar la historia cerrada inmutable y limitar `--previous-run` a un origen nativo verificado.

#### Reportes y entregas

- Separar los resúmenes públicos de la evidencia privada y verificar el comentario publicado contra el borrador canónico; corregir el contexto y volver a renderizar cuando haga falta ajustar el contenido.

### Fixed

#### Perfiles y ejecución

- Conservar el valor histórico de la selección inicial al cambiar de perfil, con referencias estables para S001/S002 y compatibilidad con referencias legacy de runs abiertos.

## 2.13.0 — 2026-10-19

### Added

#### Perfiles y ejecución

- Ampliar ABCDE con subaspectos y referencias selectivas de diseño/testabilidad, contratos/datos y seguridad/operación.

#### Ciclo de vida y recuperación

- Ofrecer selección explícita del último resultado verificado y una decisión entre consultar o repetir un alcance; rechazar búsquedas incompletas, empates y resultados no verificables.

#### Artefactos y contratos

- Agrupar archivos por alcance lógico y mostrar fecha UTC, versión revisada e ID en cada carpeta de ejecución, sin añadir fechas al informe.
- Crear consultas históricas verificadas de tres archivos, con lecturas acotadas, rechazo de transacciones activas y salida UTF-8 en Windows.

### Changed

#### Artefactos y contratos

- Introducir archive schema 8/layout 2 y clasificar archivos anteriores como incompatibles para las operaciones actuales, conservándolos sin migración. Los paquetes históricos contienen solo información verificable para consulta.

### Fixed

#### Ciclo de vida y recuperación

- Fijar las entradas del selector de destino antes de reservar un reinicio, permitir cambios explícitos de límites y recuperar la petición original sin aceptar entradas alteradas.
- Conservar la lectura y el replay de reservas nativas v2 anteriores sin identidad derivada, manteniendo bytes, hashes, operación y sucesor. Exigir nuevas reservas canónicas y rechazar retries ambiguos.

## 2.12.1 — 2026-10-18

### Added

#### Ciclo de vida y recuperación

- Permitir registrar explícitamente una negativa autorizada e idempotente con `record-restart-refusal` en la traza del origen, conservando ownership, evidencia y recursos ausentes sin afirmar rollback ni cleanup (#20, #21).

### Fixed

#### Ciclo de vida y recuperación

- Distinguir por fase las negativas de cancelación de restart con adopción comprometida o transferencia durable; compartir la observación verificada del origen y sucesor para que diagnóstico, abandono y recibo coincidan también tras un commit parcial (#20, #21; F001 del PR #23).

#### Workspaces y recursos

- Completar la taxonomía de precondiciones de coordinación y conservar sus causas; restaurar la guía de preservación ante cambios de identidad bajo lock y discriminar el retry de restart por `LockConflictError`, conservando el tipo al añadir contexto (#22).

## 2.12.0 — 2026-10-17

### Added

#### Perfiles y ejecución

- Registrar el ciclo de vida del perfil desde su selección inicial, transiciones posteriores y asignaciones afectadas; validar la selección inicial y las obligaciones del perfil efectivo antes de retener.

#### Ciclo de vida y recuperación

- Añadir lookup acotado, lectura de vigencia y decisiones explícitas para mostrar, continuar, recuperar o iniciar una revisión vinculada, sin selección automática ni exploración global del archivo.

#### Workspaces y recursos

- Registrar transferencias y recibos de limpieza de recursos; mantener `missing_unknown` cuando no hay evidencia de liberación y limitar de forma explícita las entradas retenidas y su staging.

### Changed

#### Artefactos y contratos

- Publicar el contrato de archive schema 7 y final schema 10, preservar lecturas históricas, y alinear las proyecciones full/brief y publicación con el nuevo resultado.

#### Distribución y documentación

- Documentar recuperación exacta y criterios de vigencia, selección/perfiles, trazabilidad, limpieza y entrega; añadir regresiones integradas de secuencias de extremo a extremo.

### Fixed

#### Perfiles y ejecución

- Conservar la autoridad de una selección explícita incluso frente a una recaptura automática del mismo perfil.
- Fijar la continuidad de autoridad después de otra selección explícita, rechazar recapturas automáticas incluso con texto de autoridad y comprobar la sustitución explícita autorizada mediante select-profile y su evento de traza.

#### Ciclo de vida y recuperación

- Compartir entre origen y sucesor los planes para claims ajenos y recursos ausentes, con viabilidad de recuperación explícita y razones que distinguen los claims presentes del origen. Preservar transferencias con fuente no verificable y orientar los errores del reintento exacto al diagnóstico, sin implementar rollback de los estados excluidos.
- Orientar inspect/lookup/recover hacia el abandono explícito soportado de un restart con recursos ausentes o hacia una review independiente cuando su fase ya no admite cancelación. Corregir la explicación del cleanup ajeno: elimina su sesión y no la deja disponible para adoptar; mantener explícitas las reservas de rollback de adopción y transferencia.
- Separar la integridad local del sucesor de la disponibilidad de su origen histórico y validar el abandono sin aplicar trazas antes de aceptarlo. Permitir cancelar el sucesor vacío con workspace ausente sin inventar cleanup; documentar y cubrir la limitación vigente de adopción parcial de varias sesiones.
- Completar el abandono con intent ausente, orientar la recuperación al origen correcto y repetir inputs históricos idénticos sin certificar su vigencia. Permitir cancelar explícitamente un sucesor vacío cuya adopción bloqueó un claim ajeno, conservándolo como historial terminal y recuperando su mismo recibo tras interrupciones.
- Recuperar el restart reservado tras cortes dentro de transferencias/adopciones de workspaces, respetando el lock del sucesor. Conservar checkpoints interrumpidos del origen sustituido como historial provisional, con acciones realizables y limpieza de claims independiente; precisar el contenido real de la entrega breve.
- Corregir colisiones de evidencias entre checkpoints, reinicios legacy sin ID y recuperación del sucesor reservado ante cortes reales del proceso; validar entradas antes del intent y permitir su abandono explícito antes de preparar el sucesor.
- Alinear diagnóstico/recuperación/cleanup de claims ausentes o de un origen superseded; rechazar temprano estructuras malformadas y trabajo sobre asignaciones sustituidas. Verificar ejemplos CLI extraídos de Markdown y corregir sus contratos y referencias de hallazgos.
- Hacer idempotentes las operaciones de reinicio interrumpidas, registrar traspasos de controlador y resolver la identidad de harness vigente para cada run sucesor.

#### Workspaces y recursos

- Serializar registro, transferencia y cleanup por sesión además del run, sin alterar el estado del checkout; abrir archivos de lock sin seguir enlaces y verificar su identidad antes de escribir.
- Resolver el directorio Git común mediante la consulta portable --git-common-dir, tanto para respuestas relativas como absolutas, conservando los guards de enlaces de sesión y coordinación.
- Excluir record-artifact con el mismo lock por sesión y releer el manifiesto antes de guardarlo; impedir registros perdidos o un registro informado mientras cleanup elimina la sesión, con reintento explícito después del conflicto.
- Distinguir conflictos reales de coordinación de errores de Git, permisos, rutas y decodificación; conservar causas de E/S y devolver errores JSON en la CLI sin reclasificarlos como contención. La cobertura de la taxonomía, la guía de preservación tras cambios de identidad y el retry tipado de restart tienen seguimiento diferido en [#22](https://github.com/omarfrancodev/comprehensive-code-review/issues/22) (F068–F070).

## 2.11.0 — 2026-10-12

### Changed

#### Artefactos y contratos

- Final review schema 9 vincula checks locales con ejecutores y versiones/snapshots retenidos; distingue inspección estática, CI externo y reuso sin inventar worktrees.
- Mantener lectura de final schemas 1–8 sin migración, archive 6 y packet/trace 1. El visor independiente requiere soporte para final schema 9; no se verifica aquí.

### Fixed

#### Ciclo de vida y recuperación

- Retener con expectativa explícita del schema y exigir un gate completo de resultado, fuentes y limpieza antes de declarar cierre durable. El cierre revalida fuentes, también en reintentos idempotentes.

#### Reportes y entregas

- Proyectar entregas full/brief por tipo de campo, preservando IDs, perfiles, estados y relaciones frente a colisiones con comandos; rechazar identidades privadas, incluidas rutas UNC normalizadas con `/`, antes de escribir el destino.

## 2.10.0 — 2026-10-12

### Added

#### Harness e integraciones

- Conservar el nombre original del harness y resolver una vez su ID mediante catálogo canónico versionado, con fuente, configuración explícita por sesión y diagnóstico de identidades desconocidas/contradictorias.
- Ampliar el catálogo inicial a 52 identidades en 17 familias, distinguiendo las interfaces conocidas y conservando soporte para entornos personalizados no catalogados.

### Changed

#### Perfiles y ejecución

- Registrar plan, resultados y fallback observado en coverage.execution. La invocación incluye la delegación prevista por el perfil; pocos slots usan tandas frescas. No presentar pases del mismo contexto como cumplimiento de deep/extended ni exigir una frase adicional solicitando subagentes.

#### Artefactos y contratos

- Final review schema 8 clasifica limitaciones de comportamiento, validación y ejecución: el informe privado conserva el detalle interno y la publicación comunica impacto relevante. Limitaciones históricas requieren clasificación efímera vinculada al JSON original para republicarse; lectura privada de schemas 1–7 permanece sin migración.
- Los consumidores del resultado, incluido el visor independiente, deben admitir final review schema 8; su compatibilidad no se verifica ni implementa aquí.
- Archivo schema 6 conserva la identidad durante todo el ciclo y mantiene lectura de schemas 1–5 sin migración; trace 1 permanece independiente. El cambio posterior de política de ejecución usa final review 8, con lectura de 1–7. Sin sondas, telemetría ni mediciones adicionales.
- Los consumidores de cierre.json, incluido el visor independiente, deben aceptar archive schema 6 para leer los nuevos runs. La compatibilidad del visor no se presume ni se verifica en este repositorio; su actualización corresponde al proyecto independiente.

#### Reportes y entregas

- Unificar etiquetas de IDs en negrita en reporte, comentario, seguimiento e incertidumbres y entregas completas/breves; preservar valores y anclas y escapar contenido aportado.

### Fixed

#### Artefactos y contratos

- Proteger el contexto retenido automáticamente frente a evidencia ajena, manteniendo reintentos de archivos propios inventariados o planificados. La entrega breve declara el estado de ejecución schema 8 y las reservas públicas se deduplican contra detalle fuente y resumen proyectado.
- Verificar fuentes ya retenidas contra contexto/traza antes de retener y limpiar. Mantener archive schema 6, packet/trace schema 1 y procedencia estructural en entregas completas/breves; sin otro auditor, sondeo o medida de créditos.

#### Harness e integraciones

- Normalizar mayúsculas y espacios exteriores de IDs declarados por argumento o CCR_HARNESS_ID; conservar conflictos reales y diagnósticos de IDs desconocidos sin sustituirlos silenciosamente por un alias del nombre.
- Tratar CCR_HARNESS_ID vacío o compuesto solo por espacios como configuración ausente; mantener el rechazo de IDs explícitos en blanco.
- Rechazar texto/referencias de harness no codificables en UTF-8 antes de crear el archivo de revisión, conservando referencias Unicode válidas.

## 2.9.1 — 2026-10-09

### Fixed

#### Reportes y entregas

- Incluir el círculo de cada prioridad en los conteos de Hallazgos del reporte, comentario público y entregas completas/breves, también para conteos cero.
- Unificar el renderizado de conteos confirmados y cubrir la regresión con pruebas de reportes y entregas; conservar contratos y archivos históricos sin migración.

## 2.9.0 — 2026-10-09

### Added

#### Artefactos y contratos

- Capturar occurred_at de hitos lógicos del helper; aprovechar opcionalmente tiempos del metadata ya existente del runner. Mantener recorded_at separado y tiempos externos desconocidos en null, sin sondeos ni mediciones adicionales.
- Conservar actor, executor y recorder separados, con identidades disponibles y vínculos opcionales explícitos. Rechazar destinos locales de eventos inexistentes al emitir schema 5, sin búsquedas de otras revisiones ni reescritura histórica.

### Changed

#### Artefactos y contratos

- Archivo schema 5 con processing desde el primer hito de trabajo observado, unido a la transacción de trazabilidad y su recuperación; schemas 1–4 conservan compatibilidad sin migración.

#### Distribución y documentación

- Agrupar las 20 referencias en workflow, execution, contracts, archive, reporting y maintenance; actualizar enlaces y conservar lectura selectiva por fase/rol.
- Documentar inicio, límites de observación, recuperación y organización de referencias; el contrato final 7, packets y trace 1 permanecen sin cambios. El visor continúa como proyecto independiente.

## 2.8.0 — 2026-10-09

### Added

#### Reportes y entregas

- Entrega explícita completa o breve desde el resultado retenido, con destino estable en el checkout persistente elegido y sin copiar evidencias, logs o reproducciones.
- Registro y reporte portables, resumen autocontenido y contexto adicional opcional para supuestos, fuentes analizadas, estado observado de implementación y pendientes.
- Convenciones de solicitud --profile, --delivery y --output, equivalentes al lenguaje natural explícito; perfil y entrega se eligen por separado.

### Changed

#### Perfiles y ejecución

- Perfiles focused/standard/deep/extended: economy y balanced permanecen como alias de entrada. El contrato final 7 conserva las estrategias y gates existentes; los registros históricos mantienen sus esquemas, nombres y representación.

#### Artefactos y contratos

- Archivo interno e historial conservados; handoff histórico compatible sin generarlo en los nuevos flujos de entrega.

#### Distribución y documentación

- README más breve con definiciones y ejemplos; instalación, actualización y uso detallado en documentación separada.

## 2.7.0 — 2026-10-09

### Added

#### Artefactos y contratos

- Conservar trazabilidad compacta del ciclo de revisión con participantes, procedencia, tiempos observados, relaciones y comprobaciones de integridad; sin registrar cada búsqueda ni recopilar mediciones por defecto.

#### Reportes y entregas

- Añadir ID público de revisión y formatos estables de hallazgos/checks, conservando referencias y excepciones históricas explícitas en el seguimiento.
- Generar opcionalmente handoff.md para transferir revisiones de MR/PR o locales desde el mismo resultado, separando correcciones confirmadas de decisiones pendientes y conservando el archivo fuera del proyecto por defecto.

### Changed

#### Perfiles y ejecución

- Formalizar referencias y estados del re-review, incluyendo asuntos no reevaluados. Contrastar comentarios de otros formatos después del descubrimiento independiente y antes de la verificación agrupada.

#### Artefactos y contratos

- Evolucionar contratos finales y de archivo con compatibilidad de lectura de los registros históricos y sin modificar revisiones cerradas.

#### Reportes y entregas

- Mostrar siempre Hallazgos y conteos confirmados P0–P3; conservar prioridad/icono/ID en H3 y título en H4. Presentar la evidencia de checks ya recopilada sin duplicar los detalles del defecto.

## 2.6.0 — 2026-10-07

### Added

#### Perfiles y ejecución

- Add automatic/explicit extended with at most five justified discovery reviewers and one grouped verification batch. Automatic selection requires deep mechanisms and four/five independent assignments that cannot be covered by a three-reviewer plan; preserve valid work when escalating.

### Changed

#### Perfiles y ejecución

- Explicit ABCDE assignment briefs name areas/aspects, affected flows/files/interfaces, questions/invariants and expected evidence/coverage. Related areas share owners; dedicated reviewers require distinct needs, not a quota per letter.

#### Artefactos y contratos

- Final schema 5 adds extended while retaining presentation, attribution, coverage and verdict gates. Schemas 1–4 preserve their existing profiles; internal packets and archive schema 3 remain unchanged.

#### Distribución y documentación

- Separate profile names from selection/use descriptions in the README table. Complete verified release dates and identify historical versions without a registered publication.

## 2.5.0 — 2026-10-07

### Changed

#### Perfiles y ejecución

- Automatic selection uses economy for demonstrated bounded scope/requirements/consumers without deep mechanisms or independent gates, deep for observable material mechanisms, otherwise balanced. Initial selection reuses common context without an extra agent or audit.
- Explicit profiles remain fixed; required project gates, isolation and evidence adequacy still apply. Automatic escalation records new facts and reuses unaffected work; no downgrade after discovery to evade verification.
- Deep assignments target named flows/invariants with two independent discovery reviewers and a justified optional third. Other flows keep ordinary coverage and substantive candidates still receive fresh verification.
- Follow-ups select on their current affected mechanisms/adjacent behavior rather than blindly inheriting the earlier profile. Existing profile enums, final schema 4 and user/public rendering remain unchanged.

## 2.4.1 — 2026-10-07

### Added

#### Ciclo de vida y recuperación

- Accept inline observed cleanup/residuals in `close` so closure needs no temporary file after registered sessions have been removed; existing cleanup-file input remains supported.

#### Artefactos y contratos

- Add read-only `validate` and `--require-retained` as the pre-cleanup gate; retention, closure and previous-run loading reject incorrect repository/scope/run paths.

#### Workspaces y recursos

- Define the pre-run scope bootstrap and add `register` for temporary sessions before discovery/execution, without creating or deleting resources.

### Changed

#### Artefactos y contratos

- Require archive helper use when executable, its exact returned run directory, and owned registered evidence sessions. Historical layouts are not current policy; native fallback must verify the same contract.
- Archive schema 3 binds layout to stored repository identity, scope, creation time and run ID without relying on surviving source checkouts. Legacy schemas 1/2 retain compatible checks without migration.
- Make selected evidence copying explicit: context provenance does not automatically retain files, and required evidence survives cleanup as part of the review contract.

## 2.4.0 — 2026-10-06

### Added

#### Workspaces y recursos

- Executor isolation, revision/snapshot, manifest and dependency decisions persist in existing context/closure. Optional --context-input verifies Git-root/common-repository/HEAD provenance without adding audit agents.

### Changed

#### Artefactos y contratos

- Normal reviews omit measurement creation/probing. Archive schema 2 retains report/record/closure with opt-in measurement evidence; legacy schema 1 archives and integrity protections remain supported.

#### Workspaces y recursos

- Builds/tests/installs/reproductions require owned project Git worktrees; blocked creation is disclosed and scratch/copy execution requires explicit user authorization. Static immutable reads remain workspace-optional.
- Compatible shared dependencies/caches/junctions remain permitted; conflicts trigger executor-owned dependencies/cache/outputs and an evidenced retry.

#### Reportes y entregas

- Final schema 4 stores explicit review/re-review/complement kind and functional subject once. Both projections use H2 review title, H3 verdict/priority/ID, H4 finding title and separate scenario/impact. Schemas 1–3, attribution, user-only ABCDE and review gates remain supported.

## 2.3.0 — 2026-10-06

### Added

#### Artefactos y contratos

- Common per-user persistent review archive with configurable root, stable repository grouping, unique runs and retained report/final record/closure/measurement availability before temporary cleanup.
- Standard-library archive helper with scope binding, atomic writes, hashes, registered temporary resources and observed closure; no resource deletion, automatic retention or cross-run context cache.

### Changed

#### Artefactos y contratos

- Schema 3 final records distinguish MR/PR responsibility from version-bound commit authors. Legacy schema 1/2 inputs remain supported; account mentions require verified mappings.

#### Harness e integraciones

- Native missing usage stays unknown with an explicit reason; account-wide credits do not become per-review consumption. No automatic native usage interception or savings claim.

### Fixed

#### Reportes y entregas

- Structural Markdown metadata/finding lists, translated user-facing values and separate user/public projections prevent soft-line-break headers from collapsing.

## 2.2.0 — 2026-10-05

### Added

#### Artefactos y contratos

- Independently versioned compact discovery candidates and verification decision deltas; optional merge preserves scenarios, amended claims and referenced check revisions without inventing final judgments.

#### Harness e integraciones

- Standard-library per-phase usage accounting, partial totals and optional runner capture of adapter-normalized counters. Unknown usage stays unknown; cached/reasoning subsets are not double-counted.

### Changed

#### Perfiles y ejecución

- Role-specific instruction loading, progressive bounded source/log access and explicit expansion/stopping checkpoints. Required gates, material uncertainty and independent balanced verification remain in force.

#### Artefactos y contratos

- Final schema 1/2, user/public report format, ABCDE user-only coverage, responsible/description checks and workspace safeguards preserved. No persistent project cache or automatic model-setting changes.

#### Distribución y documentación

- Installation update documentation for current skills CLI project/global scopes. No measured token/credit savings claimed.

## 2.1.1 — 2026-10-03

### Added

#### Distribución y documentación

- Public GitHub distribution with installation documentation for the existing `skills` CLI, project/global scope and Codex/Claude Code targets.
- Versioned ZIP download with SHA-256 checksums for manual installation without cloning.
- README covering scope, profiles, ABCDE coverage, permissions, optional helpers, updates/removal and validation.

### Changed

#### Artefactos y contratos

- Review behavior and schema unchanged from 2.1.0.

## 2.1.0 — Sin publicación registrada

### Added

#### Perfiles y ejecución

- ABCDE coverage areas map to existing flow owners without adding per-area agents or tests.

#### Reportes y entregas

- New user reports include a five-row coverage matrix with evidence/reasons and canonical finding references. Public comments omit the matrix and classifications while retaining material uncertainty.

### Changed

#### Perfiles y ejecución

- No change-risk level or quality score added; existing profile/priority/verdict rules preserved.

#### Artefactos y contratos

- Schema version 2 validates complete area coverage, references and verdict consistency. Legacy version 1 records remain supported unchanged.

## 2.0.0 — Sin publicación registrada

### Added

#### Perfiles y ejecución

- Common context/check owners and evidence layout; mode-specific references load only when relevant.
- Provisional same-cause grouping preserving scenarios, stable IDs/aliases and justified evidence reuse across incremental reviews.

#### Artefactos y contratos

- Canonical discovery, verification and final records, with an optional standard-library validator and Spanish report renderer.

#### Distribución y documentación

- Unit/CLI/workspace integration checks, executable evaluation inputs and a protocol for measuring model accuracy/cost.

### Changed

#### Perfiles y ejecución

- Observable deep-profile triggers, bounded verification and explicit same-session fallback.

#### Workspaces y recursos

- Workspace and external runner safety implementations preserved.

#### Reportes y entregas

- Fixed user/public report order, verified responsible-person metadata, separate code/description findings and precise verdict rules.

## 1.1.1 — Sin publicación registrada

### Changed

#### Perfiles y ejecución

- Preserved baseline before this revision. Includes economy/balanced/deep profiles, shared context discovery, reduced worker duplication and MR/PR description consistency checks.
