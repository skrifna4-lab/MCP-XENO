---
tab: 2) Instalación
title: Instalación Local en Python
badge: Python 3.10+
icon: terminal-square
---

### Paso 1: Instalar dependencias

```bash
git clone https://github.com/skrifna4-lab/MCP-XENO.git
cd MCP-XENO
cp .env.example .env
python -m pip install -r server/requirements.txt
```

### Paso 2: Ejecutar pruebas Smoke Test

```bash
python server/test_mcp_smoke.py
```
