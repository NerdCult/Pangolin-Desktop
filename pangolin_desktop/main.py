# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from .views.chat_view import ChatView
from .app_managers.pangolin_manager import PangolinManager

def run() -> None:
    app_manager = PangolinManager()
    _ = ChatView(app_manager)

    ui.run(native=True, title="Pangolin Desktop")