# MCP-XENO

Servidor MCP local en Python para enviar Luau al cliente Roblox mediante un ejecutor instalado por separado. Xeno es el primer adaptador; el servidor carga otro módulo de `server/adapters/` si se configura `EXECUTOR_ADAPTER`.

> Proyecto para uso educativo. Cada persona es responsable de lo que ejecuta y de respetar las reglas del juego y de los servicios que utiliza.

## Instalación

1. Instala Python y ejecuta `python -m pip install -r server/requirements.txt` desde la raíz del proyecto.
2. Descarga Xeno desde la [fuente oficial indicada por su distribuidor](https://www.xeno.now/). Guarda el ejecutable **fuera del repositorio**. Este proyecto no lo incluye ni lo actualiza.
3. Abre Xeno, inicia Roblox y usa **Attach** para adjuntar el cliente. El adaptador Xeno espera su API local en `localhost:3110` y la ruta de ejecución `/o`.
4. Copia el bloque de `client/codex.toml.example` a la configuración de tu IA, o usa `client/desktop-mcp.json.example` si acepta ese formato. Sustituye `C:\RUTA\A\MCP-XENO` por la ruta absoluta local. La IA arranca `server/mcp_server.py` por `stdio`.
   Para usar Codex, Claude Code, Gemini CLI o conectar también MCP-DEX en la misma IA, lee [la guía del cliente IA](client/CONEXION-IA.md).
5. Llama `executor_status`, `list_roblox_clients` y `get_local_player(pid)`. Para enviar Luau, usa `execute_luau(pid, script)`. Un resultado `accepted_by_xeno` no demuestra que el código haya terminado dentro de Roblox.

## Actualizaciones y otros ejecutores

Cuando Xeno publique una versión nueva, descárgala desde [xeno.now](https://www.xeno.now/), reemplaza tu copia local, abre y adjunta de nuevo. Ejecuta `check_executor_protocol` y una prueba inocua antes de continuar. Si cambian el puerto o la ruta, configura `XENO_PORT` y `XENO_PATH`; si cambia el protocolo, actualiza solo `server/adapters/xeno.py`.

Para integrar otro ejecutor, sigue `server/adapters/CONTRACT.md` y crea `server/adapters/<nombre>.py`. Selecciónalo con `EXECUTOR_ADAPTER=<nombre>`. No necesitas MCP-DEX. Un ejecutor destinado también a MCP-DEX debe permitir `loadstring`, `game:HttpGet` y peticiones HTTP desde Luau.

## Verificación y errores

Ejecuta `python -m unittest discover -s server -p "test_*.py"`. Si `executor_status` informa que el puerto no responde, abre el ejecutor y comprueba su puerto. Si Roblox aparece como proceso pero no hay cliente adjunto, usa **Attach**. Si `get_local_player` agota el tiempo, revisa la adjunción y que `writefile` funcione en el adaptador Xeno. Si una actualización cambia la API, `check_executor_protocol` puede detectar el cambio, pero no garantiza ejecución real.

## Licencias

El código propio de este puente usa la [licencia PolyForm Noncommercial 1.0.0](LICENSE): se puede estudiar, modificar y compartir para fines no comerciales. No distribuimos el ejecutable Xeno. Una [copia pública del código fuente histórico de Xeno](https://github.com/tyronetheqt/Xeno/blob/main/LICENSE) muestra Apache 2.0, que exige conservar la licencia y avisos al redistribuir ese código; **no hemos verificado que el ejecutable actual publicado en xeno.now tenga los mismos términos**.
