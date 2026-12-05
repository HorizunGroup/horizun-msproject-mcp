# Horizun MS Project MCP

[![build and test](https://github.com/HorizunGroup/horizun-msproject-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/HorizunGroup/horizun-msproject-mcp/actions/workflows/ci.yml)
[![NuGet](https://img.shields.io/nuget/v/HorizunMsProjectMcp.svg)](https://www.nuget.org/packages/HorizunMsProjectMcp)

Un servidor MCP para cronogramas de Microsoft Project. Conéctalo a Claude, Codex u otro cliente MCP
y pregúntale por un `.mpp`, un `.xml` MSPDI o un `.xer` de Primavera como le preguntarías a un
programador de obra: por dónde pasa la ruta crítica, si el cronograma pasa una auditoría DCMA, cuánto
va atrasado, qué le hace al fin de obra un atraso de dos semanas. Cuando el agente cambia algo, el
servidor vuelve a leer el archivo y solo reporta lo que de verdad cambió.

Está hecho para quienes llevan cronogramas de construcción e ingeniería, así que sigue la práctica
del PMBOK: una EDT que cumple la regla del 100 %, una línea base cargada en costo, valor ganado y
earned schedule, riesgo del cronograma, control de cambios con motivo y aprobador, y planificación
semanal lookahead.

Hecho por [Horizun Group](https://horizunhub.com/ia/). Licencia MIT. *[English](README.md)*

## Instalación en tres pasos

1. Instala el [SDK de .NET 8](https://dotnet.microsoft.com/download) si no lo tienes.
2. Instala el servidor:

   ```bash
   dotnet tool install -g HorizunMsProjectMcp
   ```

3. Conecta tu cliente:

| Cliente | Qué hacer |
|---|---|
| **Claude Desktop** | Descarga el `.mcpb` de [Releases](https://github.com/HorizunGroup/horizun-msproject-mcp/releases/latest) y arrástralo a **Configuración → Extensiones**. La extensión instala el servidor, así que puedes saltarte el paso 2. |
| **Claude Code** | `claude mcp add horizun-msproject-mcp -- horizun-msproject-mcp` |
| **Codex** | `codex mcp add horizun-msproject-mcp -- horizun-msproject-mcp` |
| **ChatGPT** | Necesita un puente HTTPS delante del servidor stdio. [Cómo, y qué considerar antes.](docs/INSTALL.md#chatgpt) |

Las instrucciones completas por cliente, con la ruta de plugin y cómo desinstalar, están en
[docs/INSTALL.md](docs/INSTALL.md). Para actualizar: `dotnet tool update -g HorizunMsProjectMcp`.

## Qué le puedes pedir

- «Abre `C:\obras\edificio.mpp` y dime qué tareas están en la ruta crítica.»
- «Corre la revisión DCMA de 14 puntos y explícame cada falla en palabras sencillas.»
- «Estamos al 30 de junio. ¿Cuánto vamos atrasados y cuánto dan el SPI y el CPI?»
- «¿Qué recursos quedan sobreasignados el mes que viene?»
- «Si la excavación se corre dos semanas, ¿qué pasa con la fecha de fin?»
- «Agrega un curado de 5 días después de la losa del piso 3 y vincúlalo fin a comienzo.»
- «Compara el cronograma actual con la línea base y dame las tareas que más se movieron.»
- «Aprende de estos tres proyectos terminados y arma el borrador del cronograma de la torre nueva.»

## Requisitos

| | |
|---|---|
| **Sistema operativo** | Windows, macOS o Linux. |
| **Entorno de ejecución** | SDK de .NET 8. Sin Java: MPXJ está compilado a .NET con IKVM. |
| **Microsoft Project** | Opcional. Sin él, la lectura, el análisis, el DCMA y el valor ganado usan las fechas que ya trae el archivo, y un motor propio reprograma cuando se lo pides ([sus límites](#sin-microsoft-project)). Con Project de escritorio instalado en Windows, el propio Project calcula las fechas y el servidor puede guardar `.mpp` nativo. |
| **Formatos** | Ver [Formatos](#formatos). |

## Seguridad: qué sale de tu PC

- **El servidor no hace llamadas de red ni tiene telemetría.** Corre como proceso hijo de tu cliente
  MCP por stdio. No abre ningún puerto ni escucha conexiones.
- **Tu cliente de IA sí ve los resultados.** Lo que devuelve el servidor (nombres de tareas, fechas,
  costos) llega al cliente, y el cliente lo envía al proveedor del modelo. Es como pegar el
  cronograma en el chat.
- **Acceso a archivos**: el servidor lee y escribe los archivos que el cliente le indica, con los
  permisos de tu cuenta. No recorre tu disco por su cuenta. Un agente al que le pidas «abre el
  cronograma» puede abrir cualquier archivo que tú puedas abrir. Además de esos archivos, escribe
  copias temporales en tu carpeta temporal y, junto al cronograma, un historial `.hzpmo.json`, un
  `.hzbim.json` cuando vinculas tareas a un modelo y, si un guardado en `.mpp` no pasa la verificación,
  la copia rechazada para que la revises.
- **Microsoft Project**: en Windows, el servidor maneja Project por COM con tu cuenta. Si Project no
  está abierto, arranca una instancia oculta y la cierra al terminar. Si ya tienes Project abierto,
  trabaja al lado de tus documentos y nunca los cierra.
- **Instalación**: `dotnet tool install` descarga el paquete de nuget.org y nada más.
- **Dependencias**: los archivos de cronograma los lee MPXJ.Net, en una versión sin avisos de
  seguridad conocidos (la 16.11.0 al escribir esto).
- **Binarios firmados**: la DLL del servidor está firmada por HORIZUN GROUP S.A.S. con un certificado
  de firma de código de Certum. Puedes comprobarlo con `Get-AuthenticodeSignature` en PowerShell.
- **Publicación**: las versiones llegan a NuGet con Trusted Publishing desde GitHub Actions, sin clave
  de API de larga duración. Detalles y cómo reportar una vulnerabilidad: [SECURITY.md](SECURITY.md).

---

## Qué lo distingue

| | |
|---|---|
| **Solo .NET 8** | Una sola herramienta .NET. Sin JVM, sin licencia de Microsoft Project, sin driver de pago. |
| **Las fechas de Microsoft Project** | Donde Project está instalado, el propio Project calcula cada fecha que reporta este servidor. En siete cronogramas reales (8.823 tareas), sus recálculos coincidieron con Project en todas las tareas, al minuto. [Cómo.](#las-fechas-las-de-microsoft-project) |
| **Escrituras verificadas** | Microsoft Project ignora en silencio algunas escrituras: fechas automáticas, restricciones duras, totales de las tareas de resumen, costos calculados. Aquí nada se reporta como aplicado hasta que se vuelve a leer del modelo y coincide. |
| **Evaluación DCMA de 14 puntos** | El estándar habitual para juzgar si un cronograma es lo bastante sólido para gestionar la obra. El chequeo 12 inyecta un atraso de 600 días y mide qué se mueve. |
| **Recupera la lógica que falta** | Un cronograma bien dibujado en el Gantt pero nunca vinculado es un defecto común. Las fechas ya dicen el orden: el servidor lo lee, comprueba que se repite igual en cada unidad (piso, apartamento) y propone los vínculos que faltan. |
| **Opciones de recuperación medidas** | Cada opción se aplica a una copia del cronograma, se reprograma y se reporta con la fecha de fin que de verdad produce. Si una opción no recupera nada, lo dice. |
| **Aprende de proyectos pasados** | Dale cronogramas terminados y te dice cuánto duró de verdad cada actividad y qué la suele preceder, y con eso arma un cronograma nuevo. |
| **Puente BIM** | Vincula tareas con elementos del modelo por código, convierte cantidades medidas en propuestas de duración y produce las fechas por elemento que mueven el 4D en Navisworks y los tableros de avance en Power BI. |

---

## Las 27 herramientas

**Sesión** — `project_health` · `project_open` · `project_save`

`project_health` es un médico, no un ping. Detecta Microsoft Project, prueba si su servidor COM
*realmente arranca*, y cuando no, devuelve el diagnóstico HRESULT y los pasos de reparación. No es
hipotético: esta máquina dio `CO_E_SERVER_EXEC_FAILURE` con un registro perfectamente válido, y el
primer paso de la ruta de reparación que emite es lo que lo arregló.

**Lectura** — `project_info` · `tasks_query` · `links_query` · `resources_query` · `timephased_query`

Filtrado, paginado, con selección de campos. Las tareas se direccionan por su `uid` estable; el `id`
de fila es solo para mostrar, porque se corre apenas insertas una tarea y direccionar por él edita
la tarea equivocada.

**Análisis** — `schedule_analyze` · `schedule_qa` · `baseline_compare`

Calculado en el servidor, para que el agente haga una pregunta en vez de traerse dos mil tareas al
contexto. Ruta crítica, distribución de holguras, cadena conductora, sobreasignación día a día,
DCMA-14 y valor ganado completo (BCWS/BCWP/ACWP, SPI, CPI, EAC, TCPI) — denominado en costo donde el
cronograma lo tiene, en horas-hombre donde tiene horas, y ponderado por duración donde no tiene
ninguno de los dos, que es la mayoría. El reporte dice cuál usó.

**Escritura** — `tasks_write` · `links_write` · `resources_write` · `calendars_write` · `schedule_update`

Por lotes, tipadas, verificadas. Los ciclos se rechazan antes de aplicarse, nombrando la cadena
culpable. Los calendarios se editan por completo: la semana laboral y sus horas (sábado medio o
completo, turnos), excepciones laborables y no laborables con su horario, el calendario del proyecto
y los de tareas y recursos. Las tareas aceptan tipo, condicionada por el esfuerzo, costo fijo, un
costo de línea base que no toca sus fechas, y un esquema entero en un solo lote; los recursos, tarifas,
tarifa de horas extra, unidad de material y unidades máximas que Project de verdad ve.
`schedule_update` op `level_resources` nivela con el nivelador de Microsoft Project, opcionalmente solo
dentro de la holgura. Una cosa no se ofrece: mover una tarea a otra posición del esquema. Pedirla
obtiene un rechazo que la nombra — una operación a medias es peor que una ausente.

**Planeación** — `schedule_recovery` · `schedule_scenarios` · `schedule_target` · `schedule_sequence` · `schedule_learn` · `schedule_generate`

Reprogramación medida, no afirmada. `schedule_recovery` encuentra lo atrasado, lo ordena por cuánto
cronograma cuelga detrás, y prueba cada palanca — quitar retrasos en la cadena conductora, traslapar
entregas cuando va la mitad de la predecesora, comprimir las críticas más largas, trabajar sábados
completos, y todas juntas — sobre una copia desechable, y reporta la fecha de fin que cada una produce
de verdad, y por qué descartó cada palanca. `schedule_scenarios` compara lado a lado alternativas que
defines tú — cambios de calendario, recursos, tareas y lógica juntos —: fin, costo, sobreasignación,
tareas críticas, sin confirmar nada. `schedule_target` pone a prueba una fecha que te entregaron y nombra
el trabajo que la red no sostiene. `schedule_sequence` recupera la lógica que falta leyendo el orden
que las propias fechas ya declaran. `schedule_learn` extrae de cronogramas terminados cuánto toma de
verdad cada actividad y qué suele ir antes; `schedule_generate` lo convierte en un primer borrador,
una tarea por apartamento o piso, secuenciado como la historia dice que se siguen los oficios.

Dale a `schedule_learn` una exportación del modelo junto con los cronogramas y mide **rendimientos**
— lo que una cuadrilla realmente sacó en un día — cruzando cantidades con tareas por el código
compartido. `schedule_generate` dimensiona entonces las duraciones con las cantidades del proyecto
nuevo, en vez de copiar una duración recordada, porque lo que viaja entre proyectos es el
rendimiento y lo que cambia es la cantidad. Entrega una exportación por cronograma, en el mismo
orden: los rendimientos se miden por proyecto, y sumar las cantidades entre proyectos los inflaría
todos.

Un borrador solo puede estar tan bien secuenciado como los cronogramas de los que aprendió. Donde
las fuentes enlazan cada actividad consigo misma unidad tras unidad pero nunca con los oficios
vecinos, ambas herramientas lo dicen y dan el número.

**Control de proyecto** — `schedule_risk`, y aspectos PMO de las herramientas de arriba

- **Riesgo cuantitativo del cronograma** (`schedule_risk`): Monte Carlo sobre la lógica de la red, los
  cuatro tipos de vínculo y sus desfases, con rangos de tres puntos por tarea o una dispersión por
  defecto, contada en horas laborables del calendario del proyecto (sábados de media jornada y desfases
  transcurridos incluidos) y anclada en el fin del propio cronograma, así que la corrida más probable es
  el cronograma. Fin P10/P50/P80/P90, probabilidad de cumplir una meta y la línea base, contingencia al P80,
  impulsores del riesgo por criticidad y sensibilidad. Con semilla, se repite exacto.
- **Informe de estado del periodo** (aspecto `status_report` de `schedule_analyze`): planeado vs
  ganado, SPI, CPI, SPI(t) de earned schedule, EAC por tres métodos, TCPI, fin pronosticado, hitos en
  riesgo, principales problemas y la tendencia de cada corte registrado.
- **Cronograma cargado en costo** (op `load_budget` de `schedule_update`): un presupuesto por código,
  el mismo con que se vincula el BIM, repartido en las tareas como costo; se reportan las líneas que
  ninguna tarea lleva. La medida `s_curve` de `timephased_query` devuelve PV, EV y AC acumulados, en
  dinero cuando hay costos.
- **Control integrado de cambios**: re-basar exige `reason` (y acepta `approvedBy`); cada línea base,
  carga de presupuesto y lote de edición confirmado queda registrado con su impacto en el fin
  (aspecto `change_log`).
- **Planificación de intervalo corto** (aspecto `lookahead`): el trabajo de las próximas semanas con
  sus restricciones, listas vs restringidas, y PPC contra el compromiso de la semana anterior (Last Planner).
- **Disciplina de EDT**: `schedule_qa` revisa la regla del 100% (resúmenes vacíos, costo o recursos
  en resúmenes, códigos EDT duplicados, resúmenes con un solo hijo); el formato `wbs_dictionary` de
  `project_export` escribe el diccionario de la EDT.

La historia (cortes, compromisos, cambios) vive junto al cronograma en `<nombre>.hzpmo.json`, así
sobrevive a cualquier herramienta que escriba el .mpp después.

**Interoperabilidad** — `project_export` · `project_import` · `bim_link` · `bim_sync`

CSV, JSON, MSPDI, XER y PMXML de Primavera, `.mpp` nativo, y un dataset con forma para Power BI. Las
importaciones planean antes de escribir.

### Lo que cuesta tenerlo cargado

Las 27 herramientas presentan unos **13.500 tokens** de esquema, en cada prompt, mientras el servidor
esté conectado. Ese es el precio honesto de la superficie y conviene saberlo antes de decidir
cargarla. Es también la razón de que se mantenga cerca de 25: la alternativa más grande trae 79
herramientas, y pasado cierto punto un agente no sostiene su propia superficie en la cabeza lo
suficiente para elegir bien dentro de ella.

---

## Los dos contratos

**Nada se da por aplicado hasta verificarlo.** La respuesta de una escritura trae qué quedó, qué se
rechazó y por qué — con la razón, no un código — y el impacto medido sobre el cronograma: cuántas
tareas se movieron, cómo cambió la fecha de fin, si la ruta crítica cambió y cuánta holgura negativa
apareció.

**Una corrida en seco es una simulación real.** `dryRun: true` copia el cronograma en profundidad,
aplica el lote, lo reprograma con el motor de ruta crítica, mide la diferencia y bota la copia. Los
números de impacto son observados, no pronosticados.

---

## Honestidad de capacidades

`project_health` publica una matriz de capacidades, y las herramientas la respetan. Dos cosas se
quedan en `false` en el backend de archivo y **rechazan en vez de aproximar**:

- **`write_native_mpp`** — ninguna biblioteca puede autorar el formato binario. Donde Microsoft
  Project está instalado, el guardado se delega en él y obtienes un `.mpp` genuino; donde no, te da
  MSPDI y una explicación.
- **`level_resources`** — la heurística de nivelación de Microsoft Project no está publicada.
  Cualquier imitación sería otra respuesta con el mismo nombre.

Guardar encima de una línea base que ya tiene datos también se rechaza, salvo que lo pidas
explícitamente. La línea base es el registro del plan original contra el que se mide toda variación,
y después no se puede recuperar del archivo.

## Las fechas: las de Microsoft Project

**Donde Microsoft Project está instalado, las fechas las calcula Microsoft Project.** Recalcular,
reprogramar después de una escritura, las corridas en seco, las opciones de recuperación, las fechas
objetivo y la prueba de ruta crítica del DCMA le entregan el cronograma a Project, lo dejan calcular
y toman de vuelta las fechas que él calculó. `project_health` lo reporta como
`schedulingEngine: microsoft-project`.

Medido, no supuesto. En siete cronogramas reales de obra — de 21 a 5.984 tareas, 8.823 en total
contando resúmenes, con tareas divididas, trabajo en curso, jornadas de 9 horas y medio sábado —
recalcular a través de este servidor reprodujo las fechas que calcula Microsoft Project en **todas las
tareas de todos los cronogramas, al minuto**, y dejó el avance exactamente como lo tenía Project. Las escrituras se midieron igual: un cambio de duración, un porcentaje de avance o un
vínculo nuevo hecho por este servidor, y el mismo cambio hecho a mano en Project, dieron las mismas
fechas y el mismo avance tarea por tarea, resúmenes incluidas.

Llegar ahí exigió más que abrir el archivo en Project. La importación de XML del propio Project no
reproduce a Project: en un cronograma real de 126 tareas, volver a abrir incluso **su propia**
exportación XML puso todas las tareas en otras fechas. Estas son las causas, y la entrega a Project
resuelve cada una:

- **Tareas sin recurso.** Una tarea sin recurso igual lleva una asignación de relleno, y al importarla
  Project la programa con el calendario de ese recurso de relleno en vez del de la tarea. Se omite
  cuando no dice nada que la tarea no diga ya.
- **Tareas divididas.** El trabajo que empieza, se pausa y sigue guarda sus pausas solo en el reparto
  día por día de la asignación, así que ese reparto viaja también.
- **Trabajo en curso.** Una tarea en curso vuelve de la importación XML con parte de lo trabajado
  pasado a lo restante. Por eso el avance nunca se toma de ese viaje: cuando una escritura lo cambia,
  cambia con las reglas de Project — una duración mayor conserva lo ya trabajado, un porcentaje nuevo
  arranca o termina la tarea — y las resúmenes lo consolidan como lo hace Project.
- **Filas en blanco.** Una fila insertada en Project y dejada vacía no es una tarea para Project, pero se
  lee como una fechada al inicio del proyecto, y una resumen de un cronograma real creció dos años hacia
  atrás para alcanzarla. Viaja como la fila en blanco que es.

Recalcular el cronograma de 4.753 tareas toma unos 20 segundos, casi todo dentro de Project.

**Si tienes Project abierto**, se usa tal como está. Microsoft Project es de instancia única —
cualquier automatización, incluida la de este servidor, cae en la copia que estás usando —, así que
este servidor nunca oculta tu ventana, nunca recalcula ni cierra tus documentos, y solo toca una copia
temporal que abrió él mismo, verificando antes de cada paso que el documento activo siga siendo esa
copia. Quedas en el documento que tenías activo.

### Sin Microsoft Project

MPXJ lee y escribe archivos de cronograma pero no los *programa*, así que también hay un motor de ruta
crítica propio — pasada hacia adelante y hacia atrás, holgura total y libre, los cuatro tipos de
relación, retrasos, restricciones, fechas límite, fechas reales y el calendario de cada tarea. Es el
que corre en macOS, Linux y los Windows sin Project.

> ### ⚠️ Ese motor no es el programador de Microsoft Project
>
> Reproduce a Project exactamente en cronogramas construidos con este servidor, no en los importados:
> en cuatro archivos reales coincidió con las fechas de inicio de Project en el 100%, 69%, 23% y 23% de
> las tareas. No implementa tipos de tarea, programación condicionada por el esfuerzo, fechas
> impulsadas por recursos, tareas manuales o divididas, ni duraciones transcurridas. Por eso, sin
> Project, un cronograma importado nunca se reprograma en silencio — sus fechas siguen siendo las de
> Project hasta que pidas las de este motor explícitamente con `schedule_update op='recalculate'`, que
> te advierte primero. La lectura, el análisis, el DCMA-14 y el valor ganado corren sobre las fechas
> que el archivo ya trae y no se ven afectados.

---

## Construir y probar desde el código

```bash
cd src/HorizunMsProjectMcp && dotnet build && cd ../..
python tools/acceptance-test.py   # 65 chequeos, todas las herramientas de punta a punta
python tools/scheduler-test.py    # 45 chequeos, corrección del motor de ruta crítica
python tools/planning-test.py     # 52 chequeos, reprogramación y aprendizaje
python tools/robustness-test.py   # 34 chequeos, concurrencia y entrada hostil
python tools/smoke-test.py        # 15 chequeos, entorno y capacidades
python tools/packaging-test.py    # 33 chequeos, la metadata que lee cada cliente
python tools/imported-file-test.py   # 16 chequeos, construir sobre un archivo guardado por Project
python tools/planner-features-test.py  # 32 chequeos, calendarios, costos, esquema, escenarios, solo lectura
python tools/project-engine-test.py  # 29 chequeos, Microsoft Project como motor (requiere Project)
```

**321 chequeos**, ejecutados sobre JSON-RPC real contra el servidor corriendo, en Windows y en
Linux. Con Microsoft Project instalado, las suites corren con Project calculando las fechas, y
`project-engine-test.py` compara el servidor contra Project haciendo lo mismo a mano — fechas, avance
y resúmenes, tarea por tarea — y verifica que un Project que tengas abierto quede exactamente como
estaba. El trabajo de Linux es la evidencia de la afirmación de portada: corre en una máquina sin JVM
y sin Microsoft Project.

La suite de robustez es la que importa para confiar en esto con un cliente real: cuarenta
escrituras en vuelo a la vez sobre el mismo documento, rutas hostiles, tamaños de página absurdos,
nombres no latinos. El modelo de objetos de MPXJ no es seguro entre hilos y un cliente MCP puede
encadenar llamadas sin esperar — sin protección, sesenta escrituras concurrentes fallaron todas y
dejaron el documento inservible. Hoy cada documento tiene su propio candado, reentrante porque
varias herramientas están construidas sobre otras.

Más allá de las suites, el servidor se condujo por el ciclo completo de trabajo de un programador
sobre dos cronogramas de obra en producción — uno de 5.985 tareas y otro de 170 MB y 1.937 tareas —
abriendo, auditando, sacando línea base, registrando avance, midiendo valor ganado y exportando el
dataset de Power BI.

---

## Formatos

**Lee** `.mpp` `.mpt` `.mpx` · MSPDI `.xml` · Primavera `.xer` `.pmxml` · Asta `.pp` · Planner ·
GanttProject y más, a través de [MPXJ](https://www.mpxj.org/).

**Escribe** MSPDI `.xml` (Microsoft Project lo abre nativamente) · `.mpx` · `.xer` y `.pmxml` de
Primavera · Planner · SDEF · JSON · CSV · dataset de Power BI · `.mpp` nativo donde Microsoft
Project esté instalado.

## Contribuir

[CONTRIBUTING.md](CONTRIBUTING.md) explica los contratos que un cambio tiene que mantener y cómo se
publica una versión. Los reportes de error y los pull requests son bienvenidos.

## Licencia

MIT. Ver [LICENSE](LICENSE) y [NOTICE](NOTICE) — MPXJ es LGPL-2.1-or-later y sus ensamblados viajan
dentro del paquete.
