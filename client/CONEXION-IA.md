# Conectar una IA a MCP-XENO

La propia IA es el cliente MCP. Arranca `server/mcp_server.py` por `stdio` en la **misma PC** donde Xeno está abierto. Este proyecto funciona sin MCP-DEX.

La skill instalable está en `client/skills/mcp-xeno/SKILL.md`; guía la selección de PID y la verificación de resultados, pero debes registrar también el servidor MCP.

## Codex

Copia `codex.toml.example` a tu configuración de Codex y sustituye la ruta por la ruta absoluta local. Reinicia Codex; después llama `executor_status`, `list_roblox_clients` y `check_executor_protocol`. Elige un PID adjunto antes de `execute_luau(pid, script)`.
Para recibir el primer valor o error del cliente usa `execute_luau_observed(pid, script)`, que genera su propio código de supervisión.

## Claude Code y Gemini CLI

Ambos admiten servidores locales `stdio`. En su bloque `mcpServers`, configura el comando `python` y la ruta absoluta del archivo como argumento:

```json
{
  "mcpServers": {
    "executor-local": {
      "command": "python",
      "args": ["<RUTA_ABSOLUTA_MCP_XENO>/server/mcp_server.py"]
    }
  }
}
```

Claude Code puede usar esta entrada en `.mcp.json`; Gemini CLI la usa en `settings.json`. Configura la ruta real en tu equipo. El ejecutor Xeno debe estar abierto y adjunto a Roblox, y su API local debe responder en el puerto configurado.

## Si también instalas MCP-DEX

Añade la conexión HTTP de Dex como **otra entrada** del mismo cliente IA: `https://<TU_DOMINIO>/mcp` con token Bearer. Dex sigue funcionando de forma independiente en tu servidor. Xeno puede ejecutar el cargador Luau que genera Dex, pero cualquier ejecutor compatible también puede hacerlo.

Las dos herramientas `execute_luau` no son equivalentes: la de Xeno recibe `pid` y `script`; la de Dex recibe `sessionId` y `code`. Indica siempre a la IA qué servidor y qué objetivo debe usar.

Si no aparecen herramientas, revisa que Python y las dependencias estén instalados, reinicia la IA y comprueba que el servidor no escriba mensajes de depuración en `stdout` del transporte MCP.
