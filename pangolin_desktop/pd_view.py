# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from pathlib import Path
from .views.chat_view import ChatView
from pangolin_app_core.core.interfaces.app_manager import AppManager
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager

def run_pangolin_desktop(app_manager: AppManager | None = None, local_only: bool = True):
    _ = ChatView(app_manager if app_manager else PangolinManager())

    ui.run(
        native=True, 
        title="Pangolin Desktop",
        reconnect_timeout=30,
        favicon=Path(__file__).parent.joinpath('icon.ico'),
        host='127.0.0.1' if local_only else '0.0.0.0',
        port=8080,
        show=False)