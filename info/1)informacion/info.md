---
tab: 1) Información
title: Servidor Local con Adaptador Reemplazable
icon: file-text
callout:
  label: Arquitectura Desacoplada
  text: Define EXECUTOR_ADAPTER para cambiar de backend sin modificar una sola línea del núcleo MCP.
---

**MCP-XENO** provee un servidor MCP liviano en Python orientado a pruebas educativas locales.

### Estructura

| Archivo | Función |
| :--- | :--- |
| `server/mcp_server.py` | Punto de entrada MCP y despacho |
| `server/adapters/loader.py` | Cargador dinámico de adaptadores |
| `server/adapters/xeno.py` | Implementación base para Xeno |
| `server/test_mcp_smoke.py` | Verificación automática del puente |
