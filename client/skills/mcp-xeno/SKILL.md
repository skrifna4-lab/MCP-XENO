---
name: mcp-xeno
description: Usa el MCP local de un ejecutor Roblox para elegir un cliente, enviar Luau y comprobar el resultado mediante una respuesta supervisada. Aplica al servidor MCP-XENO y a adaptadores compatibles.
---

# MCP-XENO: operar desde una IA

MCP-XENO corre en la PC de la persona mediante `stdio`. Xeno.exe es un programa externo y su API local suele estar en `http://localhost:3110`; ese puerto **no** es la URL pública de un servidor MCP. El cliente MCP es la IA. No pidas contraseña o token MCP para Xeno.

## Preparar la conexión

1. Si la IA aún no ve las herramientas, instala Python y `server/requirements.txt`, configura `server/mcp_server.py` como MCP `stdio` y reinicia la IA. El repositorio incluye ejemplos en `client/`.
2. Pide a la persona que abra Roblox y adjunte el cliente en el ejecutor. Consulta `executor_status` y `check_executor_protocol`.
3. Consulta `list_roblox_clients`. Si hay varios PID, identifica el correcto con `get_local_player(pid)` antes de ejecutar. Si `RBXClients` es 0, el usuario debe pulsar **Attach**.

## Ejecutar y comprobar

- Para un script corto que devuelve un valor, usa `execute_luau_observed(pid, script, timeout_seconds)`. La herramienta envuelve el código, lo compila, lo ejecuta y espera una respuesta `writefile` con una marca aleatoria; devuelve `value`, `value_type` o `error`. `execution_verified: true` significa que recibió la respuesta del cliente. Si `reply_timeout`, no afirmes que el código terminó.
- Para scripts que quedan activos o tardan más que el tiempo de espera, usa `execute_luau(pid, script)`. `accepted_by_xeno` solo confirma aceptación HTTP. Verifica luego un efecto observable o consulta una herramienta que pueda responder.
- Si la persona pide ejecutar **su** script pero aún no lo ha proporcionado, pide el código Luau **completo**, no el token del servidor ni un fragmento de URL. Si la IA escribió el script, envíalo directamente y muestra al usuario la respuesta relevante.
- El resultado supervisado convierte valores complejos a texto y devuelve solo el primer valor. Para recopilar más datos, devuelve una cadena JSON desde Luau.

## Cuando también existe MCP-DEX

Son dos conexiones independientes. Si Dex creó una sesión y devolvió `loader`, pasa el **cargador completo** a `execute_luau(pid, loader)`. Luego verifica `session_status` en Dex; el cargador inicia un cliente persistente y no conviene esperar su finalización con `execute_luau_observed`. Xeno no necesita Dex para funcionar.

## Diagnóstico

- Puerto cerrado: abre el ejecutor o configura su adaptador y puerto.
- `RBXClients: 0`: adjunta Roblox en el ejecutor.
- PID incorrecto: vuelve a listar procesos y confirma `LocalPlayer`.
- `reply_timeout`: revisa que el ejecutor ofrezca `writefile`, la ruta `XENO_WORKSPACE` y el tiempo de espera. Una aceptación HTTP no sustituye esa comprobación.
- Otro ejecutor: selecciona `EXECUTOR_ADAPTER` y cumple `server/adapters/CONTRACT.md`.
