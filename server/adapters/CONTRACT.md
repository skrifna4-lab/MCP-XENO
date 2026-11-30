# Contrato de un adaptador de ejecutor

Agrega `server/adapters/<nombre>.py` con una función `create_adapter()`. Selecciónalo con `EXECUTOR_ADAPTER=<nombre>` al iniciar el servidor MCP.

El objeto devuelto debe implementar:

- `status() -> dict`: disponibilidad y capacidades observadas.
- `list_roblox_clients() -> list[dict]`: clientes seleccionables, cada uno con `pid`.
- `execute_script(pid: int, script: str) -> dict`: entrega Luau al PID y deja claro si fue aceptado o si se verificó su ejecución.

Opcionalmente puede implementar `check_protocol() -> dict`, `get_local_player(pid: int) -> dict` y `execute_observed(pid: int, code: str, timeout_seconds: float) -> dict`. El MCP responde que la capacidad no está disponible cuando falta. `execute_observed` debe distinguir aceptación del ejecutor de una respuesta real del cliente Roblox.

Para conectar también MCP-DEX, el ejecutor debe permitir que el Luau enviado use `loadstring`, `game:HttpGet` y una función HTTP tipo `request`. Esto se comprueba en el cliente Roblox; MCP-XENO no instala MCP-DEX.
