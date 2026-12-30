# Horizun MS Project MCP: un servidor MCP para que un agente de IA lea, audite y actualice cronogramas de Microsoft Project

**Horizun MS Project MCP** es un servidor Model Context Protocol (MCP) de código abierto para cronogramas de **Microsoft Project**. Con él, un agente de IA en Claude, ChatGPT o Codex lee, audita y actualiza un `.mpp`, un `.xml` MSPDI o un `.xer` de Primavera: ruta crítica, revisión DCMA de 14 puntos, valor ganado y escenarios de fechas. Lo hace Horizun Group (Miami, USA) para quienes programan obra e ingeniería. Licencia MIT. Funciona en Windows y Linux.

![Horizun MS Project MCP conecta Claude, ChatGPT o Codex con archivos de cronograma y con Microsoft Project](docs/img/how-it-works.es.svg)

**v1.6.4** · 27 herramientas · Windows y Linux · Claude Desktop, Claude Code, Codex y ChatGPT · diciembre de 2026 · *[English](README.md)*

**[Descargar](https://github.com/HorizunGroup/horizun-msproject-mcp/releases/latest)** · [Guía de instalación](docs/INSTALL.md) · [Referencia](docs/REFERENCE.es.md) · [Edición Pro](https://horizunhub.com/apps/horizun-msproject-mcp-pro/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp)

[![NuGet](https://img.shields.io/nuget/v/HorizunMsProjectMcp.svg)](https://www.nuget.org/packages/HorizunMsProjectMcp)

## Qué le puedes pedir a un agente de IA sobre un cronograma de Project

- «Abre `C:\obras\edificio.mpp` y dime qué tareas están en la ruta crítica.»
- «Corre la revisión DCMA de 14 puntos y explícame cada falla en palabras sencillas.»
- «Estamos al 30 de junio. ¿Cuánto vamos atrasados y cuáles son el SPI y el CPI?»
- «¿Qué recursos están sobreasignados el mes entrante?»
- «Si la excavación se atrasa dos semanas, ¿qué pasa con la fecha de fin?»
- «Aprende de estos tres proyectos terminados y arma el borrador del cronograma de la torre nueva.»

## Instalar Horizun MS Project MCP en tres pasos

1. Instala el [SDK de .NET 8](https://dotnet.microsoft.com/download) si no lo tienes.
2. Instala el servidor:

   ```bash
   dotnet tool install -g HorizunMsProjectMcp
   ```

3. Conecta tu cliente:

| Cliente | Qué hacer |
|---|---|
| **Claude Desktop** | Descarga el `.mcpb` de [Releases](https://github.com/HorizunGroup/horizun-msproject-mcp/releases/latest) y suéltalo en **Settings → Extensions**. Instala el servidor por su cuenta: puedes saltarte el paso 2. |
| **Claude Code** | `claude mcp add horizun-msproject-mcp -- horizun-msproject-mcp` |
| **Codex** | `codex mcp add horizun-msproject-mcp -- horizun-msproject-mcp` |
| **ChatGPT** | Necesita un puente HTTPS delante del servidor stdio. [Cómo, y qué pesar antes.](docs/INSTALL.md#chatgpt) |

Después pídele al agente que llame `project_health`: dice con qué motor trabajas y qué puede hacer. Cada cliente: [docs/INSTALL.md](docs/INSTALL.md) (en inglés). Para actualizar: `dotnet tool update -g HorizunMsProjectMcp`.

## Compatibilidad: sistemas, formatos y clientes de IA

A diciembre de 2026:

| | |
|---|---|
| Sistema operativo | Windows o Linux. En Linux, instala también `libfontconfig1` (Debian y Ubuntu: `sudo apt install libfontconfig1`); hace falta para abrir un `.mpp` |
| Entorno | SDK de .NET 8. Sin Java |
| Microsoft Project | Opcional. Con Project de escritorio en Windows, el propio Project calcula las fechas y el servidor guarda `.mpp` nativo |
| Lee | `.mpp`, `.mpt`, `.mpx`, `.xml` MSPDI, `.xer` y `.pmxml` de Primavera, `.pp` de Asta, Planner, GanttProject |
| Escribe | `.xml` MSPDI, `.mpx`, `.xer` y `.pmxml` de Primavera, JSON, CSV, un conjunto de datos para Power BI y `.mpp` nativo donde hay Project |
| Clientes de IA | Claude Desktop, Claude Code, Codex, ChatGPT (con un puente HTTPS) y cualquier cliente MCP por stdio |

## Qué cubren las 27 herramientas

| Área | Qué puede hacer el agente |
|---|---|
| Lectura | Tareas, vínculos, recursos y datos por periodo, con filtros y páginas |
| Análisis | Ruta crítica, holguras, ruta conductora, sobreasignación, revisión DCMA de 14 puntos, comparación con la línea base, valor ganado (SPI, CPI, EAC, TCPI) |
| Escritura | Tareas, vínculos, recursos y calendarios por lotes; cada lote se ensaya antes y se relee después de aplicarlo |
| Planificación | Opciones de recuperación con la fecha de fin que da cada una, escenarios, fechas objetivo, lógica faltante y borradores aprendidos de cronogramas terminados |
| Control del proyecto | Riesgo del cronograma por Monte Carlo, informe de corte, línea base con costo, registro de cambios, lookahead |
| Intercambio | CSV, JSON, MSPDI, Primavera, datos para Power BI y un puente BIM que une tareas con elementos del modelo para el 4D |

Herramienta por herramienta: [referencia](docs/REFERENCE.es.md#las-27-herramientas).

## Ediciones Community y Pro

Este repositorio es la edición Community: gratis, de código abierto, licencia MIT, 27 herramientas. [Horizun MS Project MCP Pro](https://horizunhub.com/apps/horizun-msproject-mcp-pro/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp) tiene 36 herramientas y trabaja dentro de Microsoft Project como lo harías tú: avance por periodo, líneas base, nivelación, los campos personalizados de tu oficina, vistas y varios proyectos a la vez. Se instala con [Horizun Suite](https://horizunhub.com/apps/horizun-suite/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp) y viene en el [plan Pro de Horizun](https://horizunhub.com/precios/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## Project junto a Revit, Navisworks, Civil 3D y Power BI

Horizun hace un servidor MCP para cada programa. Se pasan el trabajo con archivos de formato definido que el agente lleva de uno al siguiente: este servidor une las tareas con los elementos de [Horizun Revit MCP](https://github.com/HorizunGroup/horizun-revit-mcp) por un código compartido, propone duraciones a partir de las cantidades del modelo y entrega las fechas por elemento para el 4D en Navisworks y los datos para [Horizun PBI MCP](https://github.com/HorizunGroup/horizun-pbi-mcp). Qué conexiones están probadas en vivo: [ecosistema Horizun](https://horizunhub.com/ecosistema/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## Seguridad y privacidad

- **Sin llamadas de red ni telemetría.** El servidor corre como proceso hijo de tu cliente MCP, por stdio. No abre puertos.
- **Toca los archivos que tú nombras.** Lee y escribe con los permisos de tu cuenta y no busca en tu disco. Si tienes Project abierto, nunca cierra tus documentos.
- **Versiones firmadas.** El DLL del servidor va firmado por HORIZUN GROUP S.A.S. con un certificado de firma de código de Certum.

Detalle: [qué sale de tu PC](docs/REFERENCE.es.md#seguridad-qué-sale-de-tu-pc) · [SECURITY.md](SECURITY.md).

## Cursos

La Academia de Horizun enseña este MCP: [Opera agentes en Microsoft Project](https://horizunhub.com/academia/microsoft-project-con-ia/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp), con certificado verificable. Gratis con una cuenta: el nivel 1 de [Opera agentes de IA desde cero](https://horizunhub.com/academia/agentes-ia-desde-cero/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## Preguntas frecuentes

### ¿Qué es un MCP para Microsoft Project?

Es un programa que conecta un asistente de IA con los cronogramas de Microsoft Project por medio del Model Context Protocol (MCP), el estándar abierto con el que los clientes de IA usan herramientas. Con uno instalado, el asistente abre el archivo y trabaja sobre sus tareas, vínculos y fechas. Horizun MS Project MCP es uno, con 27 herramientas.

### ¿Cómo conectar Claude con Microsoft Project?

Instala Horizun MS Project MCP. En Claude Desktop sueltas el `.mcpb` de la última versión en Settings → Extensions. En Claude Code corres `dotnet tool install -g HorizunMsProjectMcp` y luego `claude mcp add`. Después le pides a Claude que abra el cronograma por su ruta.

### ¿Se puede revisar un cronograma con IA sin tener Project instalado?

Sí. Sin Microsoft Project, la lectura, el análisis, la revisión DCMA y el valor ganado usan las fechas que ya trae el archivo. Funciona en Windows y en Linux. Con Project de escritorio en Windows, el propio Project recalcula las fechas después de cada cambio y el servidor guarda `.mpp` nativo. Auditar no exige licencia de Project.

### ¿La IA puede sacar la ruta crítica y hacer la revisión DCMA de 14 puntos?

Sí. `schedule_analyze` entrega la ruta crítica, las holguras y la ruta conductora, y `schedule_qa` corre la revisión DCMA de 14 puntos: lógica faltante, adelantos, retrasos, tipos de vínculo, restricciones duras, holguras altas y negativas, duraciones largas, fechas inválidas, recursos, tareas incumplidas, prueba de ruta crítica, CPLI y BEI. El agente explica cada falla y nombra las tareas.

### ¿La IA puede cambiar mi cronograma? ¿Cómo sé qué cambió?

Sí. Toda escritura se ensaya primero: el lote se aplica a una copia, se reprograma y se reportan las tareas que se mueven y la nueva fecha de fin. Al aplicarlo, el servidor relee el cronograma y dice campo por campo qué quedó aplicado y qué se rechazó, con el motivo. Guardar sobre una línea base existente se rechaza si no lo pides.

### ¿Funciona con Primavera P6?

Lee archivos `.xer` y `.pmxml` de Primavera y escribe ambos formatos, así que un cronograma de P6 se audita, se analiza y se exporta sin tener Primavera instalado. No se conecta a una base de datos de P6 ni a Primavera Cloud: trabaja con archivos exportados.

### ¿Horizun MS Project MCP es gratis?

Sí. La edición Community de este repositorio es gratuita y de código abierto, con licencia MIT. Se instala desde NuGet o como extensión de Claude Desktop. La edición Pro, de pago y con 36 herramientas, viene con el plan Pro de Horizun.

### ¿Mi cronograma sale de mi computador?

El servidor no envía nada: no hace llamadas de red ni tiene telemetría. Lo que devuelve una herramienta, como nombres de tareas, fechas y costos, llega al cliente de IA que conectaste y de ahí a su proveedor del modelo. Es como pegar el cronograma en el chat.

### ¿Quién hace Horizun MS Project MCP?

Horizun Group, firma de ingeniería digital para construcción con sede en Miami, USA, desde 2018. También hace los servidores MCP de Autodesk Revit, Navisworks, Civil 3D y Power BI, todo en [horizunhub.com](https://horizunhub.com/?utm_source=github&utm_medium=readme&utm_campaign=horizun-msproject-mcp).

## Documentación

| Documento | Qué cubre |
|---|---|
| [Guía de instalación](docs/INSTALL.md) (en inglés) | Cada cliente, configuración, verificación y desinstalación |
| [Referencia](docs/REFERENCE.es.md) | Las 27 herramientas, los dos contratos, la matriz de capacidades y los formatos |
| [Las fechas: las de Microsoft Project](docs/REFERENCE.es.md#las-fechas-las-de-microsoft-project) | Quién calcula las fechas con y sin Project, y los límites del motor propio |
| [Construir y probar desde el código](docs/REFERENCE.es.md#construir-y-probar-desde-el-código) | Las suites de prueba y qué demuestra cada una |
| [Contribuir](CONTRIBUTING.md) · [Cambios](CHANGELOG.md) | Los contratos que un cambio debe mantener; historial de versiones |

## Licencia y marcas

MIT. Ver [LICENSE](LICENSE) y [NOTICE](NOTICE): MPXJ es LGPL-2.1-or-later y sus ensamblados viajan dentro del paquete. Microsoft y Microsoft Project son marcas del grupo de empresas Microsoft; Primavera es marca de Oracle. Horizun MS Project MCP no está afiliado a ellas ni cuenta con su respaldo.
