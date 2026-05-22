"""Cliente de Ollama: envía peticiones al servidor local y devuelve la respuesta en streaming."""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass, field
from typing import Generator, Optional

import requests

from config import MODEL, OLLAMA_URL, REQUEST_TIMEOUT, SYSTEM_PROMPTS


class OllamaError(RuntimeError):
    """Error específico de comunicación con Ollama."""


@dataclass
class Metricas:
    """Métricas devueltas por Ollama al terminar una respuesta.

    Los campos de duración vienen en nanosegundos desde la API de Ollama.
    """

    total_duration_ns: int = 0
    load_duration_ns: int = 0
    prompt_eval_count: int = 0
    prompt_eval_duration_ns: int = 0
    eval_count: int = 0
    eval_duration_ns: int = 0
    wall_seconds: float = 0.0

    @property
    def tokens_por_segundo(self) -> float:
        if self.eval_duration_ns <= 0:
            return 0.0
        return self.eval_count / (self.eval_duration_ns / 1_000_000_000)

    @property
    def total_segundos(self) -> float:
        if self.total_duration_ns > 0:
            return self.total_duration_ns / 1_000_000_000
        return self.wall_seconds

    def resumen(self) -> str:
        return (
            f"⏱  {self.total_segundos:.2f}s   "
            f"📝 {self.eval_count} tokens   "
            f"⚡ {self.tokens_por_segundo:.1f} tok/s   "
            f"(prompt: {self.prompt_eval_count} tok)"
        )


@dataclass
class Resultado:
    texto: str = ""
    metricas: Metricas = field(default_factory=Metricas)


def verificar_servidor() -> bool:
    """Comprueba si el servidor de Ollama está accesible."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        return r.status_code == 200
    except requests.RequestException:
        return False


def modelo_disponible(modelo: str = MODEL) -> bool:
    """Comprueba si el modelo configurado ya está descargado."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if r.status_code != 200:
            return False
        nombres = [m.get("name", "") for m in r.json().get("models", [])]
        return any(n == modelo or n.startswith(modelo.split(":")[0]) for n in nombres)
    except requests.RequestException:
        return False


def _stream_chat(
    messages: list[dict], metricas_out: Metricas
) -> Generator[str, None, None]:
    """Llama a /api/chat en streaming. Produce tokens y rellena `metricas_out`."""
    payload = {"model": MODEL, "messages": messages, "stream": True}
    inicio = time.perf_counter()
    try:
        with requests.post(
            f"{OLLAMA_URL}/api/chat",
            json=payload,
            stream=True,
            timeout=REQUEST_TIMEOUT,
        ) as r:
            if r.status_code != 200:
                raise OllamaError(
                    f"Ollama devolvió {r.status_code}: {r.text[:200]}"
                )
            for linea in r.iter_lines():
                if not linea:
                    continue
                try:
                    data = json.loads(linea.decode("utf-8"))
                except json.JSONDecodeError:
                    continue
                if "message" in data and "content" in data["message"]:
                    yield data["message"]["content"]
                if data.get("done"):
                    metricas_out.total_duration_ns = int(data.get("total_duration", 0))
                    metricas_out.load_duration_ns = int(data.get("load_duration", 0))
                    metricas_out.prompt_eval_count = int(data.get("prompt_eval_count", 0))
                    metricas_out.prompt_eval_duration_ns = int(
                        data.get("prompt_eval_duration", 0)
                    )
                    metricas_out.eval_count = int(data.get("eval_count", 0))
                    metricas_out.eval_duration_ns = int(data.get("eval_duration", 0))
                    break
    except requests.RequestException as exc:
        raise OllamaError(f"Fallo de conexión con Ollama: {exc}") from exc
    finally:
        metricas_out.wall_seconds = time.perf_counter() - inicio


def _imprimir_stream(
    messages: list[dict], mostrar_metricas: bool = True
) -> Resultado:
    """Imprime tokens en tiempo real y devuelve el texto completo + métricas."""
    metricas = Metricas()
    partes: list[str] = []
    for token in _stream_chat(messages, metricas):
        sys.stdout.write(token)
        sys.stdout.flush()
        partes.append(token)
    print()
    if mostrar_metricas:
        # Color tenue para no robar protagonismo al contenido
        print(f"\033[90m{metricas.resumen()}\033[0m")
    return Resultado(texto="".join(partes), metricas=metricas)


def consulta_simple(modo: str, contenido_usuario: str) -> Resultado:
    """Hace una consulta puntual usando el system prompt del modo dado."""
    if modo not in SYSTEM_PROMPTS:
        raise ValueError(f"Modo desconocido: {modo}")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPTS[modo]},
        {"role": "user", "content": contenido_usuario},
    ]
    return _imprimir_stream(messages)


def chat_iterativo(historial: list[dict], mensaje_usuario: str) -> Resultado:
    """Continúa una conversación, mutando el historial in-place."""
    if not historial:
        historial.append({"role": "system", "content": SYSTEM_PROMPTS["chat"]})
    historial.append({"role": "user", "content": mensaje_usuario})

    resultado = _imprimir_stream(historial)
    historial.append({"role": "assistant", "content": resultado.texto})
    return resultado
