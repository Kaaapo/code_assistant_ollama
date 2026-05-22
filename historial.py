"""Utilidades para guardar el historial del chat en formato Markdown."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from config import MODEL

CARPETA_HISTORIAL = Path("historial")


def _nombre_archivo(nombre: str | None) -> Path:
    CARPETA_HISTORIAL.mkdir(exist_ok=True)
    if nombre:
        base = nombre.strip().replace(" ", "_")
        if not base.endswith(".md"):
            base += ".md"
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        base = f"chat_{ts}.md"
    return CARPETA_HISTORIAL / base


def guardar_chat_md(historial: list[dict], nombre: str | None = None) -> Path:
    """Guarda el historial del chat en un archivo Markdown legible.

    El historial es la lista de mensajes con roles system/user/assistant.
    Devuelve la ruta del archivo creado.
    """
    ruta = _nombre_archivo(nombre)
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lineas: list[str] = []
    lineas.append(f"# Historial de chat")
    lineas.append("")
    lineas.append(f"- **Fecha:** {ahora}")
    lineas.append(f"- **Modelo:** `{MODEL}`")
    lineas.append(f"- **Mensajes:** {sum(1 for m in historial if m['role'] != 'system')}")
    lineas.append("")
    lineas.append("---")
    lineas.append("")

    for msg in historial:
        rol = msg.get("role", "")
        contenido = msg.get("content", "").rstrip()
        if rol == "system":
            lineas.append("## 🛠 Instrucciones del sistema")
            lineas.append("")
            lineas.append(f"> {contenido}")
        elif rol == "user":
            lineas.append("## 👤 Usuario")
            lineas.append("")
            lineas.append(contenido)
        elif rol == "assistant":
            lineas.append("## 🤖 Asistente")
            lineas.append("")
            lineas.append(contenido)
        lineas.append("")

    ruta.write_text("\n".join(lineas), encoding="utf-8")
    return ruta.resolve()


def guardar_consulta_md(
    modo: str, entrada_usuario: str, respuesta: str, metricas_resumen: str = ""
) -> Path:
    """Guarda una consulta puntual (no-chat) en Markdown."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = _nombre_archivo(f"{modo}_{ts}.md")
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    contenido = (
        f"# Consulta: {modo}\n\n"
        f"- **Fecha:** {ahora}\n"
        f"- **Modelo:** `{MODEL}`\n"
        f"- **Métricas:** {metricas_resumen}\n\n"
        f"---\n\n"
        f"## 👤 Entrada\n\n"
        f"{entrada_usuario.rstrip()}\n\n"
        f"## 🤖 Respuesta\n\n"
        f"{respuesta.rstrip()}\n"
    )
    ruta.write_text(contenido, encoding="utf-8")
    return ruta.resolve()
