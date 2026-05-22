"""Punto de entrada: menú interactivo del asistente de programación."""

from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except (AttributeError, OSError):
    pass

from colorama import Fore, Style, init as colorama_init

from assistant import (
    OllamaError,
    chat_iterativo,
    consulta_simple,
    modelo_disponible,
    verificar_servidor,
)
from config import MODEL
from historial import guardar_chat_md, guardar_consulta_md

colorama_init(autoreset=True)


BANNER = f"""{Fore.CYAN}{Style.BRIGHT}
╔══════════════════════════════════════════════╗
║       CODE ASSISTANT — Powered by Ollama     ║
║              LLM 100% Local                  ║
╚══════════════════════════════════════════════╝{Style.RESET_ALL}
  Modelo: {Fore.YELLOW}{MODEL}{Style.RESET_ALL}
"""

MENU = f"""
{Fore.GREEN}  1){Style.RESET_ALL} Explicar código
{Fore.GREEN}  2){Style.RESET_ALL} Revisar código (encontrar bugs)
{Fore.GREEN}  3){Style.RESET_ALL} Generar código
{Fore.GREEN}  4){Style.RESET_ALL} Refactorizar código
{Fore.GREEN}  5){Style.RESET_ALL} Chat libre
{Fore.RED}  0){Style.RESET_ALL} Salir
"""


def leer_multilinea(prompt_msg: str) -> str:
    """Lee texto multilínea hasta que el usuario escriba END en una línea sola."""
    print(f"{Fore.YELLOW}{prompt_msg}{Style.RESET_ALL}")
    print(f"{Fore.LIGHTBLACK_EX}(termina escribiendo {Fore.WHITE}END{Fore.LIGHTBLACK_EX} en una línea sola){Style.RESET_ALL}")
    lineas: list[str] = []
    while True:
        try:
            linea = input()
        except EOFError:
            break
        if linea.strip() == "END":
            break
        lineas.append(linea)
    return "\n".join(lineas).strip()


def _preguntar_guardar(modo: str, entrada: str, resultado) -> None:
    """Ofrece guardar una consulta puntual en Markdown."""
    try:
        resp = input(
            f"{Fore.LIGHTBLACK_EX}¿Guardar esta respuesta en .md? (s/N): {Style.RESET_ALL}"
        ).strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return
    if resp == "s":
        ruta = guardar_consulta_md(
            modo, entrada, resultado.texto, resultado.metricas.resumen()
        )
        print(f"{Fore.GREEN}✔ Guardado en: {ruta}{Style.RESET_ALL}")


def opcion_explicar() -> None:
    codigo = leer_multilinea("Pega el código a explicar:")
    if codigo:
        print(f"\n{Fore.CYAN}--- Explicación ---{Style.RESET_ALL}")
        resultado = consulta_simple("explicar", codigo)
        _preguntar_guardar("explicar", codigo, resultado)


def opcion_revisar() -> None:
    codigo = leer_multilinea("Pega el código a revisar:")
    if codigo:
        print(f"\n{Fore.CYAN}--- Revisión ---{Style.RESET_ALL}")
        resultado = consulta_simple("revisar", codigo)
        _preguntar_guardar("revisar", codigo, resultado)


def opcion_generar() -> None:
    descripcion = input(f"{Fore.YELLOW}Describe lo que necesitas: {Style.RESET_ALL}").strip()
    if descripcion:
        print(f"\n{Fore.CYAN}--- Código generado ---{Style.RESET_ALL}")
        resultado = consulta_simple("generar", descripcion)
        _preguntar_guardar("generar", descripcion, resultado)


def opcion_refactorizar() -> None:
    codigo = leer_multilinea("Pega el código a refactorizar:")
    if codigo:
        print(f"\n{Fore.CYAN}--- Refactor ---{Style.RESET_ALL}")
        resultado = consulta_simple("refactorizar", codigo)
        _preguntar_guardar("refactorizar", codigo, resultado)


def opcion_chat() -> None:
    print(f"{Fore.LIGHTBLACK_EX}Modo chat. Comandos: "
          f"{Fore.WHITE}/guardar [nombre]{Fore.LIGHTBLACK_EX}, "
          f"{Fore.WHITE}/limpiar{Fore.LIGHTBLACK_EX}, "
          f"{Fore.WHITE}/salir{Fore.LIGHTBLACK_EX}.{Style.RESET_ALL}")
    historial: list[dict] = []
    while True:
        try:
            msg = input(f"{Fore.GREEN}tú> {Style.RESET_ALL}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not msg:
            continue

        if msg.lower() in {"/salir", "/exit", "/quit"}:
            if any(m["role"] != "system" for m in historial):
                try:
                    resp = input(
                        f"{Fore.LIGHTBLACK_EX}¿Guardar el chat antes de salir? (s/N): {Style.RESET_ALL}"
                    ).strip().lower()
                except (EOFError, KeyboardInterrupt):
                    resp = ""
                if resp == "s":
                    ruta = guardar_chat_md(historial)
                    print(f"{Fore.GREEN}✔ Guardado en: {ruta}{Style.RESET_ALL}")
            return

        if msg.lower().startswith("/guardar"):
            partes = msg.split(maxsplit=1)
            nombre = partes[1] if len(partes) > 1 else None
            if not any(m["role"] != "system" for m in historial):
                print(f"{Fore.YELLOW}No hay mensajes para guardar todavía.{Style.RESET_ALL}")
                continue
            ruta = guardar_chat_md(historial, nombre)
            print(f"{Fore.GREEN}✔ Historial guardado en: {ruta}{Style.RESET_ALL}")
            continue

        if msg.lower() == "/limpiar":
            historial.clear()
            print(f"{Fore.LIGHTBLACK_EX}(historial limpiado){Style.RESET_ALL}")
            continue

        print(f"{Fore.CYAN}asistente>{Style.RESET_ALL} ", end="")
        try:
            chat_iterativo(historial, msg)
        except OllamaError as exc:
            print(f"{Fore.RED}Error: {exc}{Style.RESET_ALL}")


OPCIONES = {
    "1": opcion_explicar,
    "2": opcion_revisar,
    "3": opcion_generar,
    "4": opcion_refactorizar,
    "5": opcion_chat,
}


def comprobaciones_iniciales() -> bool:
    if not verificar_servidor():
        print(f"{Fore.RED}✘ No se pudo conectar con Ollama en http://localhost:11434{Style.RESET_ALL}")
        print(f"  Asegúrate de tener Ollama instalado y en ejecución.")
        print(f"  Descárgalo en: {Fore.CYAN}https://ollama.com/download{Style.RESET_ALL}")
        return False
    if not modelo_disponible():
        print(f"{Fore.YELLOW}⚠ El modelo '{MODEL}' no está descargado.{Style.RESET_ALL}")
        print(f"  Ejecuta: {Fore.CYAN}ollama pull {MODEL}{Style.RESET_ALL}")
        return False
    print(f"{Fore.GREEN}✔ Conectado a Ollama. Modelo '{MODEL}' listo.{Style.RESET_ALL}")
    return True


def main() -> int:
    print(BANNER)
    if not comprobaciones_iniciales():
        return 1

    while True:
        print(MENU)
        try:
            opcion = input(f"{Fore.YELLOW}Elige una opción: {Style.RESET_ALL}").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            return 0

        if opcion == "0":
            print("Hasta luego.")
            return 0

        accion = OPCIONES.get(opcion)
        if not accion:
            print(f"{Fore.RED}Opción inválida.{Style.RESET_ALL}")
            continue

        try:
            accion()
        except OllamaError as exc:
            print(f"{Fore.RED}Error de Ollama: {exc}{Style.RESET_ALL}")
        except KeyboardInterrupt:
            print(f"\n{Fore.LIGHTBLACK_EX}(interrumpido){Style.RESET_ALL}")


if __name__ == "__main__":
    sys.exit(main())
