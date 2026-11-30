"""Load a local executor adapter without changing the MCP tools."""

import importlib
import os
import re


def load_adapter():
    name = os.getenv("EXECUTOR_ADAPTER", "xeno").strip().lower()
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        raise ValueError("EXECUTOR_ADAPTER debe ser un nombre de módulo sencillo")
    module = importlib.import_module(f"adapters.{name}")
    adapter = module.create_adapter()
    for method in ("status", "list_roblox_clients", "execute_script"):
        if not callable(getattr(adapter, method, None)):
            raise TypeError(f"El adaptador {name} no implementa {method}")
    return name, adapter
