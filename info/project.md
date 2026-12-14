---
ficha_version: 2
slug: mcp-xeno
title: MCP-XENO
version: 1.0.0
owner: SKRIFNA
category: IA / MCP
status: activo
visibility: public
featured: false
source: github
repo: skrifna4-lab/MCP-XENO
branch: main
license: MIT / Open-Source
build: passing
icon: terminal
images:
  cover: cover.webp
  og: og.jpg
  card: card.webp
diagram:
  title: ARQUITECTURA MODULAR DE ADAPTADORES MCP-XENO
  footer: Python MCP Server · Adapter Contract · Xeno Bridge
  nodes:
    - id: ai
      name: Desktop / Codex MCP
      role: Cliente IA
      tip: Configuración JSON / TOML local
    - id: srv
      name: server/mcp_server.py
      role: Núcleo Python
      tip: Despacha scripts mediante adapter activo
      accent: true
    - id: adp
      name: adapters/xeno.py
      role: Adaptador Intercambiable
      tip: Sigue server/adapters/CONTRACT.md
  edges:
    - from: ai
      to: srv
      label: MCP Local
    - from: srv
      to: adp
      label: EXECUTOR_ADAPTER
      accent: true
specs:
  platform: Python / Luau Adapter
  delivery: Repositorio vivo
  rating: 5
deliverables:
  - Servidor Python mcp_server.py con carga dinámica vía EXECUTOR_ADAPTER
  - Contrato documentado para implementar nuevos ejecutores en server/adapters/
  - Tests de humo (test_bridge.py y test_mcp_smoke.py)
stack:
  - name: Python
    ext: .PY
    role: Servidor MCP local y loader de adaptadores
    version: v3.10+
    icon: python
  - name: Contract
    ext: .MD
    role: Especificación CONTRACT.md extensible
    version: v1
    icon: default
ecosystem:
  - MCP Python
  - Adapter Pattern
  - Xeno Bridge
cta:
  title: Iniciar implementación
  badge: Disponible
  text: ¿Necesitas adaptar o desplegar este proyecto en tu propia infraestructura? Solicita soporte directo.
  guarantees:
    - icon: shield
      label: Soporte 1-a-1
    - icon: refresh-cw
      label: Updates incluidos
request_options:
  - Instalación y configuración asistida
  - Despliegue dedicado en VPS / Docker
  - Adaptación personalizada a tu flujo
card:
  summary: Servidor MCP local en Python para enviar código Luau con patrón de adaptador intercambiable (Xeno por defecto).
  tag: IA / MCP
  icon: terminal
---
