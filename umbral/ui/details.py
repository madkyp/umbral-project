"""Ficha de solo lectura y comprobaciones locales de un juego."""
from pathlib import Path
from gi.repository import Adw, Gtk
from .. import engines, playtime, runners
from ..i18n import _
from .game_settings import GameSettings


def show_details(win, game):
    ctl = win.ctl
    dialog = Adw.Dialog(title=game.name, content_width=510, content_height=640)
    view = Adw.ToolbarView()
    view.add_top_bar(Adw.HeaderBar())
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16, margin_start=20,
                  margin_end=20, margin_bottom=20)
    box.append(win._cover(game))
    win._flush_css()
    box.append(Gtk.Label(label=game.name, css_classes=["title-1"], wrap=True))
    box.append(Gtk.Label(label=playtime.summary(game.playtime, game.last_played) or _("Sin partidas registradas"),
                         css_classes=["dim-label"]))
    group = Adw.PreferencesGroup(title=_("Diagnóstico local"))
    box.append(group)

    def row(title, value, ok=None):
        item = Adw.ActionRow(title=title, subtitle=value, use_markup=False, subtitle_selectable=True)
        if ok is not None:
            item.add_prefix(Gtk.Image(icon_name="emblem-ok-symbolic" if ok else "dialog-warning-symbolic",
                                      css_classes=["success" if ok else "warning"]))
        group.add(item)

    found = bool(game.exe and Path(game.exe).exists())
    row(_("Archivo o carpeta") if found else _("Ruta no encontrada"), game.exe or "—", found)
    if game.kind in engines.NATIVE_KINDS:
        prog, install = engines.engine_status(game)
        row(_("Motor"), prog, not install)
    else:
        p = ctl.cfg.prefix(game.prefix_id)
        if p:
            name = game.options.runner or p.runner
            runner = runners.resolve(name, ctl.runners)
            row(_("Prefijo"), p.path, Path(p.path).is_dir())
            row("Proton", runner.name if runner else name or "—", bool(runner))
            if p.last_runner and runner and p.last_runner != runner.name:
                row(_("Último Proton del prefijo"), p.last_runner, False)
        else:
            row(_("Prefijo"), _("Sin configurar"), False)
    status = ctl.update_status.get(game.id)
    if status:
        row(_("Versión"), status.reason or " → ".join(dict.fromkeys(filter(None, (status.local, status.remote)))) or "—",
            status.state == "ok")
    buttons = Gtk.Box(spacing=8, homogeneous=True)
    for title, action in [(_("Ver registro"), lambda: win._show_console(game.id)),
                          (_("Ajustes"), lambda: GameSettings(ctl, game).present(win))]:
        button = Gtk.Button(label=title)
        button.connect("clicked", lambda b, fn=action: (dialog.close(), fn()))
        buttons.append(button)
    box.append(buttons)
    view.set_content(Gtk.ScrolledWindow(child=box, hscrollbar_policy=Gtk.PolicyType.NEVER))
    dialog.set_child(view)
    dialog.present(win)
