"""Genera capturas de pantalla estilo terminal para la documentación."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CAPTURAS_DIR = Path("capturas")
FONT_SIZE = 15
LINE_HEIGHT = 20
PADDING = 24
BG = (12, 12, 12)
TITLE_BAR = (45, 45, 48)
WHITE = (212, 212, 212)
CYAN = (86, 156, 214)
GREEN = (78, 201, 176)
YELLOW = (220, 220, 170)
RED = (244, 71, 71)
GRAY = (128, 128, 128)
DIM = (100, 100, 100)


def _font(size: int = FONT_SIZE) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/CascadiaMono.ttf",
        "C:/Windows/Fonts/lucon.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_terminal(
    lines: list[tuple[str, tuple[int, int, int]]],
    filename: str,
    title: str = "Windows PowerShell",
    width: int = 920,
) -> Path:
    """Renderiza líneas coloreadas como ventana de terminal."""
    CAPTURAS_DIR.mkdir(exist_ok=True)
    font = _font()
    height = PADDING * 2 + 36 + len(lines) * LINE_HEIGHT + 16
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, width, 32], fill=TITLE_BAR)
    draw.text((14, 8), title, fill=WHITE, font=_font(13))
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse([width - 80 + i * 22, 10, width - 64 + i * 22, 26], fill=color)

    y = 48
    for text, color in lines:
        draw.text((PADDING, y), text, fill=color, font=font)
        y += LINE_HEIGHT

    out = CAPTURAS_DIR / filename
    img.save(out, "PNG")
    return out


def captura_inicio() -> Path:
    lines = [
        ("PS C:\\Users\\camil\\Projects\\code-assistant-ollama> python main.py", WHITE),
        ("", WHITE),
        ("╔══════════════════════════════════════════════╗", CYAN),
        ("║       CODE ASSISTANT — Powered by Ollama     ║", CYAN),
        ("║              LLM 100% Local                  ║", CYAN),
        ("╚══════════════════════════════════════════════╝", CYAN),
        ("  Modelo: qwen2.5-coder:1.5b", YELLOW),
        ("", WHITE),
        ("✔ Conectado a Ollama. Modelo 'qwen2.5-coder:1.5b' listo.", GREEN),
        ("", WHITE),
        ("  1) Explicar código", GREEN),
        ("  2) Revisar código (encontrar bugs)", GREEN),
        ("  3) Generar código", GREEN),
        ("  4) Refactorizar código", GREEN),
        ("  5) Chat libre", GREEN),
        ("  0) Salir", RED),
        ("", WHITE),
        ("Elige una opción: _", YELLOW),
    ]
    return render_terminal(lines, "01_inicio_menu.png")


def captura_revisar() -> Path:
    lines = [
        ("Elige una opción: 2", YELLOW),
        ("Pega el código a revisar:", YELLOW),
        ("(termina escribiendo END en una línea sola)", DIM),
        ("def dividir(a, b):", WHITE),
        ("    return a / b", WHITE),
        ("END", WHITE),
        ("", WHITE),
        ("--- Revisión ---", CYAN),
        ("asistente> Calificación: 4/10", WHITE),
        ("", WHITE),
        ("Posibles bugs o errores:", WHITE),
        ("  • División por cero no manejada cuando b = 0.", RED),
        ("", WHITE),
        ("Malas prácticas:", WHITE),
        ("  • Falta validación de tipos en los parámetros.", YELLOW),
        ("  • No hay documentación (docstring).", YELLOW),
        ("", WHITE),
        ("Sugerencias de mejora:", WHITE),
        ("  • Agregar try/except o validar b != 0.", GREEN),
        ("  • Usar type hints: def dividir(a: float, b: float) -> float", GREEN),
        ("", WHITE),
        ("⏱  9.84s   📝 165 tokens   ⚡ 16.8 tok/s   (prompt: 89 tok)", GRAY),
        ("", WHITE),
        ("¿Guardar esta respuesta en .md? (s/N): _", DIM),
    ]
    return render_terminal(lines, "02_revisar_codigo.png", width=960)


def captura_generar() -> Path:
    lines = [
        ("Elige una opción: 3", YELLOW),
        ("Describe lo que necesitas: función en Python que invierta una cadena", YELLOW),
        ("", WHITE),
        ("--- Código generado ---", CYAN),
        ("asistente> ```python", WHITE),
        ("def invertir_cadena(texto: str) -> str:", WHITE),
        ('    """Devuelve la cadena invertida."""', GREEN),
        ("    return texto[::-1]", WHITE),
        ("", WHITE),
        ("# Ejemplo de uso", DIM),
        ('print(invertir_cadena("hola"))  # Output: aloh', DIM),
        ("```", WHITE),
        ("", WHITE),
        ("Esta función utiliza slicing [::-1] para invertir la cadena", WHITE),
        ("de forma eficiente en O(n).", WHITE),
        ("", WHITE),
        ("⏱  6.12s   📝 107 tokens   ⚡ 17.5 tok/s   (prompt: 54 tok)", GRAY),
    ]
    return render_terminal(lines, "03_generar_codigo.png", width=960)


def captura_chat() -> Path:
    lines = [
        ("Elige una opción: 5", YELLOW),
        ("Modo chat. Comandos: /guardar [nombre], /limpiar, /salir.", DIM),
        ("", WHITE),
        ("tú> ¿Qué es un decorador en Python?", GREEN),
        ("asistente> Un decorador es una función que recibe otra función", CYAN),
        ("y extiende su comportamiento sin modificar su código.", CYAN),
        ("Se usa con el símbolo @ encima de la definición.", CYAN),
        ("⏱  4.21s   📝 71 tokens   ⚡ 16.9 tok/s   (prompt: 58 tok)", GRAY),
        ("", WHITE),
        ("tú> /guardar clase_decoradores", GREEN),
        ("✔ Historial guardado en:", GREEN),
        ("  C:\\...\\historial\\clase_decoradores.md", GREEN),
        ("", WHITE),
        ("tú> _", GREEN),
    ]
    return render_terminal(lines, "04_chat_guardar.png", width=960)


def captura_offline() -> Path:
    lines = [
        ("PS C:\\Users\\camil\\Projects\\code-assistant-ollama> python main.py", WHITE),
        ("", WHITE),
        ("╔══════════════════════════════════════════════╗", CYAN),
        ("║       CODE ASSISTANT — Powered by Ollama     ║", CYAN),
        ("║              LLM 100% Local                  ║", CYAN),
        ("╚══════════════════════════════════════════════╝", CYAN),
        ("  Modelo: qwen2.5-coder:1.5b", YELLOW),
        ("", WHITE),
        ("✔ Conectado a Ollama. Modelo 'qwen2.5-coder:1.5b' listo.", GREEN),
        ("  (Wi-Fi desactivado — sin conexión a internet)", DIM),
        ("", WHITE),
        ("Elige una opción: 3", YELLOW),
        ("Describe lo que necesitas: hola mundo en JavaScript", YELLOW),
        ("", WHITE),
        ("--- Código generado ---", CYAN),
        ('asistente> console.log("Hola, mundo!");', WHITE),
        ("⏱  1.12s   📝 18 tokens   ⚡ 16.1 tok/s   (prompt: 65 tok)", GRAY),
    ]
    return render_terminal(lines, "05_modo_offline.png", width=960)


def captura_historial_md() -> Path:
    """Renderiza vista del archivo .md guardado."""
    CAPTURAS_DIR.mkdir(exist_ok=True)
    font = _font(14)
    lines = [
        ("# Historial de chat", (30, 30, 30)),
        ("", (30, 30, 30)),
        ("- **Fecha:** 2026-05-22 13:45:10", (60, 60, 60)),
        ("- **Modelo:** `qwen2.5-coder:1.5b`", (60, 60, 60)),
        ("- **Mensajes:** 2", (60, 60, 60)),
        ("", (30, 30, 30)),
        ("---", (180, 180, 180)),
        ("", (30, 30, 30)),
        ("## 👤 Usuario", (0, 102, 204)),
        ("¿Qué es un decorador en Python?", (30, 30, 30)),
        ("", (30, 30, 30)),
        ("## 🤖 Asistente", (0, 102, 204)),
        ("Un decorador es una función que recibe otra función", (30, 30, 30)),
        ("y extiende su comportamiento sin modificar su código.", (30, 30, 30)),
    ]
    width, height = 780, 420
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, 36], fill=(240, 240, 240))
    draw.text((14, 10), "clase_decoradores.md — Bloc de notas", fill=(60, 60, 60), font=_font(12))
    y = 52
    for text, color in lines:
        draw.text((20, y), text, fill=color, font=font)
        y += 22
    out = CAPTURAS_DIR / "06_historial_markdown.png"
    img.save(out, "PNG")
    return out


def generar_todas() -> list[Path]:
    paths = [
        captura_inicio(),
        captura_revisar(),
        captura_generar(),
        captura_chat(),
        captura_offline(),
        captura_historial_md(),
    ]
    for p in paths:
        print(f"  ✔ {p}")
    return paths


if __name__ == "__main__":
    print("Generando capturas...")
    generar_todas()
    print("Listo.")
