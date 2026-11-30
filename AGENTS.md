# Instrucciones para IA: MCP-XENO

Este repositorio contiene solo el MCP local. No necesita MCP-DEX ni incluye Xeno.exe. Usa `server/mcp_server.py` con Python y las dependencias de `server/requirements.txt`.

1. Instala dependencias: `python -m pip install -r server/requirements.txt`.
2. Indica al usuario que descargue el ejecutor de `https://www.xeno.now/` y lo abra fuera del repositorio. Debe adjuntarlo al cliente Roblox con **Attach**. Nunca descargues o ejecutes un binario de una copia no confirmada.
3. Configura el cliente de IA con `client/codex.toml.example`, `client/desktop-mcp.json.example` y `client/CONEXION-IA.md`. Sustituye la ruta de ejemplo por la ruta absoluta de `server/mcp_server.py`. Por defecto usa `stdio` y el adaptador `xeno`. Si la IA también usa MCP-DEX, registra ese servidor remoto como segunda conexión independiente.
4. Lee `client/skills/mcp-xeno/SKILL.md`. Verifica `executor_status`, elige un PID de `list_roblox_clients` y confirma identidad con `get_local_player` si el adaptador la soporta. Usa `execute_luau_observed` para obtener el primer valor o error desde Roblox; para scripts persistentes usa `execute_luau` y verifica el efecto aparte.
5. La aceptación HTTP no es confirmación de ejecución. Pide una respuesta observable o comprueba el efecto en Roblox. No uses capturas de pantalla si el estado puede consultarse por herramientas.
6. Prueba el código con `python -m unittest discover -s server -p "test_*.py"`. Para otro ejecutor, implementa el contrato de `server/adapters/CONTRACT.md` y selecciona `EXECUTOR_ADAPTER`; no cambies el servidor MCP ni MCP-DEX.

Errores frecuentes: puerto Xeno `3110` cerrado → abre el programa; `RBXClients: 0` → usa Attach; PID incorrecto → consulta la lista de clientes; fallo de `writefile` → `get_local_player` no podrá confirmar identidad; protocolo cambiado tras actualización → revisa `check_executor_protocol` y el adaptador. `--transport streamable-http` es opcional y local; la configuración de ejemplo usa `stdio`.

La licencia propia no comercial está en `LICENSE`. El ejecutable Xeno es una dependencia externa y no va al repositorio.
