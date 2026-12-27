"""Integración con el escritorio: .desktop, notificaciones y fragmento de Hyprland.

Nunca modifica la configuración de Hyprland: solo genera texto sugerido.
Los nombres de propiedades Lua (match/float/idle_inhibit/immediate/content...)
se validan con `Hyprland --verify-config`.
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from . import APP_ID, paths
from .gpu import GpuReport
from .i18n import _

# Clases XWayland de Wine/Proton. umu fija SteamGameId=umu-default -> steam_app_default;
# Wine sin Proton usa el nombre del .exe en minúsculas.
BNET_MATCH = r"^(battle\.net\.exe|steam_app_default)$"
BNET_TITLE = r"(^|.* )Battle\.net$"  # "Battle.net", "Inicio de sesión en Battle.net"...
WOW_TITLE = r"^World of Warcraft$"


def notify(summary: str, body: str = "", icon: str = APP_ID, urgency: str = "normal") -> None:
    if shutil.which("notify-send"):
        subprocess.Popen(["notify-send", "-a", "Umbral", "-i", icon, "-u", urgency, summary, body],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _lq(rx: str) -> str:
    """Regex -> cadena Lua (la barra invertida debe duplicarse)."""
    return rx.replace("\\", "\\\\")


def hyprland_snippet(report: GpuReport | None, lua: bool = True) -> str:
    nvidia = bool(report and any(g.vendor == "nvidia" for g in report.gpus))
    if lua:
        s = f'''-- Umbral: fragmento sugerido para ~/.config/hypr/hyprland.lua
-- (revísalo antes de pegarlo; Umbral no toca tu configuración)

-- La propia app: ventana flotante centrada, tamaño cómodo
hl.window_rule({{
    name = "umbral",
    match = {{ class = "{_lq("^" + re.escape(APP_ID) + "$")}" }},
    float = true,
    center = true,
    size = "1100 720",
}})

-- Battle.net (XWayland): flotante y sin desenfoque (su interfaz CEF no lo necesita)
hl.window_rule({{
    name = "umbral-battlenet",
    match = {{ title = "{_lq(BNET_TITLE)}" }},
    float = true,
    center = true,
    no_blur = true,
}})

-- World of Warcraft: opaco, sin suspensión y marcado como juego
hl.window_rule({{
    name = "umbral-wow",
    match = {{ title = "{_lq(WOW_TITLE)}" }},
    opaque = true,
    no_blur = true,
    idle_inhibit = "fullscreen",
    content = "game",
}})

-- Atajo: SUPER + G abre Umbral
hl.bind("SUPER + G", hl.dsp.exec_cmd("umbral"), {{
    description = "[Utilities] Umbral (Battle.net)",
}})
'''
    else:
        s = f'''# Umbral: fragmento sugerido para hyprland.conf
windowrule = match:class ^{re.escape(APP_ID)}$, float on, center on, size 1100 720
windowrule = match:title {BNET_TITLE}, float on, center on, no_blur on
windowrule = match:title {WOW_TITLE}, opaque on, no_blur on, idle_inhibit fullscreen, content game
bind = SUPER, G, exec, umbral
'''
    if nvidia:
        s += ('\n-- NVIDIA: HyDE ya exporta LIBVA_DRIVER_NAME=nvidia, __GLX_VENDOR_LIBRARY_NAME=nvidia\n'
              '-- y NVD_BACKEND=direct. No hace falta repetirlas. Si NO usas HyDE, añade:\n'
              '-- hl.env("LIBVA_DRIVER_NAME", "nvidia")\n'
              '-- hl.env("__GLX_VENDOR_LIBRARY_NAME", "nvidia")\n') if lua else (
              '\n# NVIDIA (solo si tu config no las define ya):\n'
              'env = LIBVA_DRIVER_NAME,nvidia\nenv = __GLX_VENDOR_LIBRARY_NAME,nvidia\n')
    return s


def verify_lua_snippet(snippet: str) -> tuple[bool, str]:
    """Valida el fragmento con el propio Hyprland (no arranca el compositor)."""
    if not shutil.which("Hyprland"):
        return False, _('Hyprland no está en el PATH')
    tmp = paths.CACHE_DIR / "snippet-check.lua"
    paths.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp.write_text(snippet)
    try:
        r = subprocess.run(["Hyprland", "--verify-config", "-c", str(tmp)],
                           capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as e:
        return False, str(e)
    out = (r.stdout + r.stderr).strip()
    return r.returncode == 0 and 'config ok' in out, out


def _exec_line() -> str:
    if shutil.which("umbral"):
        return "umbral"
    # Ejecutando desde el código fuente, sin instalar
    repo = Path(__file__).resolve().parent.parent
    return f'env PYTHONPATH={shlex.quote(str(repo))} {shlex.quote(sys.executable)} -m umbral'


def write_game_desktop(game_id: str, name: str) -> Path:
    paths.APPLICATIONS_DIR.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_-]", "-", game_id)
    f = paths.APPLICATIONS_DIR / f"umbral-{safe}.desktop"
    f.write_text(
        f'[Desktop Entry]\nType=Application\nName={name}\nComment=Lanzar con Umbral\nExec={_exec_line()} --launch {shlex.quote(game_id)}\nIcon={APP_ID}\nCategories=Game;\nTerminal=false\n')
    return f


def hyprland_float_rule(app_id: str, width: int, height: int) -> tuple[bool, str]:
    """Pide a Hyprland (en tiempo de ejecución, sin tocar la configuración) que la
    ventana de Umbral sea flotante y centrada. La regla vive hasta que se recargue
    Hyprland; Umbral la vuelve a añadir en cada arranque."""
    if not os.environ.get("HYPRLAND_INSTANCE_SIGNATURE") or not shutil.which("hyprctl"):
        return False, _('no es Hyprland')
    rx = _lq("^" + re.escape(app_id) + "$")
    lua = (f'hl.window_rule({{ name = "umbral-window", match = {{ class = "{rx}" }}, '
           f'float = true, center = true, size = "{int(width)} {int(height)}" }})')
    try:
        r = subprocess.run(["hyprctl", "eval", lua], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError) as e:
        return False, str(e)
    out = (r.stdout + r.stderr).strip()
    return r.returncode == 0 and out == "ok", out


def hyprland_hide_windows(class_rx: str, title_rx: str, seconds: int = 120) -> tuple[bool, str]:
    """Las ventanas nuevas cuya clase y título encajen con `class_rx` y `title_rx` se abren en un
    workspace especial de Hyprland, sin robar el foco ni mostrarse. Es una regla en tiempo de
    ejecución (no toca la configuración) y se desactiva sola pasados `seconds` segundos, para que
    Battle.net vuelva a verse con normalidad si lo abres tú después."""
    if not os.environ.get("HYPRLAND_INSTANCE_SIGNATURE") or not shutil.which("hyprctl"):
        return False, _('no es Hyprland')
    lua = (f'(function() local r = hl.window_rule({{ name = "umbral-hidden", '
           f'match = {{ class = "{_lq(class_rx)}", title = "{_lq(title_rx)}" }}, '
           f'workspace = "special:umbral silent" }}) r:set_enabled(true) '
           f'hl.timer(function() r:set_enabled(false) end, {{ timeout = {int(seconds) * 1000}, type = "oneshot" }}) '
           f'return "ok" end)()')
    try:
        r = subprocess.run(["hyprctl", "eval", lua], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError) as e:
        return False, str(e)
    out = (r.stdout + r.stderr).strip()
    return r.returncode == 0 and out == "ok", out

# ---------------------------------------------------------------- accesos en el gestor de archivos

def _xml_escape(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def has_places_shortcut(folder: Path) -> bool:
    uri = folder.as_uri()
    gtk = _xdg_config() / "gtk-3.0" / "bookmarks"
    kde = _xdg_data() / "user-places.xbel"
    try:
        if gtk.is_file() and any(line.split(" ", 1)[0] == uri for line in gtk.read_text().splitlines()):
            return True
        if kde.is_file() and f'href="{_xml_escape(uri)}"' in kde.read_text():
            return True
    except OSError:
        pass
    return False


def add_places_shortcut(folder: Path, title: str) -> bool:
    """Acceso a la carpeta en la barra lateral: Dolphin y los diálogos de Qt (user-places.xbel) y los de
    GTK/Nautilus (gtk-3.0/bookmarks). No duplica. Devuelve si añadió alguno."""
    import time
    folder.mkdir(parents=True, exist_ok=True)
    uri = folder.as_uri()
    added = False
    gtk = _xdg_config() / "gtk-3.0" / "bookmarks"
    lines = gtk.read_text().splitlines() if gtk.is_file() else []
    if not any(line.split(" ", 1)[0] == uri for line in lines):
        gtk.parent.mkdir(parents=True, exist_ok=True)
        gtk.write_text("\n".join(lines + [f"{uri} {title}"]) + "\n")
        added = True
    kde = _xdg_data() / "user-places.xbel"
    if kde.is_file():
        text = kde.read_text()
        href = f'href="{_xml_escape(uri)}"'
        end = text.rfind("</xbel>")
        if href not in text and end >= 0:
            entry = (f' <bookmark {href}>\n  <title>{_xml_escape(title)}</title>\n  <info>\n'
                     '   <metadata owner="http://freedesktop.org">\n    <bookmark:icon name="folder-games"/>\n'
                     '   </metadata>\n   <metadata owner="http://www.kde.org">\n'
                     f'    <ID>{int(time.time())}/umbral</ID>\n   </metadata>\n  </info>\n </bookmark>\n')
            tmp = kde.with_suffix(".xbel.umbral-tmp")
            tmp.write_text(text[:end] + entry + text[end:])
            os.replace(tmp, kde)
            added = True
    return added


def _xdg_config() -> Path:
    v = os.environ.get("XDG_CONFIG_HOME", "")
    return Path(v) if v.startswith("/") else Path.home() / ".config"


def _xdg_data() -> Path:
    v = os.environ.get("XDG_DATA_HOME", "")
    return Path(v) if v.startswith("/") else Path.home() / ".local/share"


# ---------------------------------------------------------------- Crisol (gestor de mods)

def crisol_bin() -> str | None:
    """Crisol (github.com/madkyp/crisol-app), si está instalado."""
    return shutil.which("crisol")


def open_in_crisol(game_id: str) -> bool:
    """Abre la página del juego en Crisol para gestionar sus mods."""
    exe = crisol_bin()
    if not exe:
        return False
    subprocess.Popen([exe, "--game", f"umbral:{game_id}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)
    return True
