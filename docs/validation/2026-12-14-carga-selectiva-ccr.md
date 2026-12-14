# Carga de referencias y validaciones de revisión

La comparación parte de CCR 3.11.0 con la captura de modelos ya retirada, justo antes de reorganizar la documentación. Se contaron tokens locales con `tiktoken 0.12.0` y `o200k_base` mediante `encode_ordinary` sobre cada archivo UTF-8 con saltos de línea normalizados. Cada fila suma una copia de cada archivo cargado por esa ruta. Los escenarios representan lectura de archivos completos. El consumo de una sesión depende también del diff, los resultados de herramientas, la caché y las lecturas efectivas.

| Ruta | Tokens antes | Tokens después | Reducción |
|---|---:|---:|---:|
| Entrada de la skill | 3.137 | 1.517 | 51,6 % |
| Guía común del archivo | 11.468 | 1.364 | 88,1 % |
| Archivo compacto completo | 11.468 | 2.418 | 78,9 % |
| Archivo completo, traza y prueba de check local | 13.926 | 5.754 | 58,7 % |
| Contrato del resultado vigente | 5.196 | 3.646 | 29,8 % |
| Formato del informe privado | 3.166 | 2.019 | 36,2 % |
| Worker de descubrimiento | 1.829 | 532 | 70,9 % |
| Worker de verificación | 1.829 | 856 | 53,2 % |
| Coordinador, revisión local compacta | 31.749 | 18.350 | 42,2 % |
| Coordinador, PR completo con check local y verificación | 43.966 | 30.428 | 30,8 % |

La ruta compacta lee [la guía común](../../references/archive/artifacts.md) y [la guía compacta](../../references/archive/compact-artifacts.md). La completa lee la guía común, [la guía completa](../../references/archive/full-artifacts.md), [la traza](../../references/archive/lifecycle-trace.md) y [la prueba de divulgación](../../references/archive/check-disclosure.md) cuando ejecuta el check local. Antes, la prueba de divulgación estaba dentro de la guía común. Los workers pasan del archivo completo de paquetes al [esquema común](../../references/execution/worker-packets.md) más su guía de [descubrimiento](../../references/execution/worker-discovery.md) o [verificación](../../references/execution/worker-verification.md).

Los dos escenarios de coordinador incluyen la entrada, lectura progresiva, alcance, capacidades, áreas, perfiles, identificación, contrato final, assessment e informe privado. El local usa la ruta compacta con un coordinador y sin paquetes delegados en ambas mediciones. El PR completo añade reúso, prioridad, revisores, workspaces y consolidación. Antes consultaba el archivo general de paquetes para consolidar. Los paquetes de los workers se cuentan aparte. Recuperación, publicación remota, entrega y contratos históricos quedan condicionados a cada operación.

## Validaciones del flujo

- **Compacto.** Se conserva la reserva de identidad, el catálogo de fuentes observadas y la verificación con `validate --require-complete`. La promoción comprueba los insumos fijados y reserva el sucesor antes del trabajo dependiente.
- **Completo.** Se conserva preflight de registro y descubrimiento con el plan activo, el gate de retención esperado para schema 13, la verificación antes de disponer de recursos y la lectura independiente de cierre. Se ejercitaron los rechazos de material incompleto y las recuperaciones de cierre.
- **Resultados y alcance.** Se comprobaron las 27 dimensiones, compatibilidad de paquetes, perfiles y prioridades, informes y comentarios, enlaces locales, rutas de archivo, consulta y reúso.

Se ejecutaron 310 pruebas dirigidas en el worktree. Pasaron 309 y se omitió una prueba de staging compacto porque el entorno Windows denegó la creación de enlaces duros. La selección cubrió navegación y contratos, publicación y renderizado, promoción compacta, preflight de archivo completo, persistencia, recuperación, ubicaciones históricas y reúso.
