# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from pathlib import Path
from .views.chat_view import ChatView
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from .guardrail.confirm_tool_guardrail import ConfirmToolGuardrail

def run_pangolin_desktop(
        app_manager: PangolinManager | None = None,
        native: bool = True,
        auto_open_browser: bool = False,
        local_only: bool = True, 
        reconnect_timeout: int = 30,
        port: int = 8080,
        **kwargs):
    '''
    Assigns app_manager to the Pangolin Desktop ChatView or a default PangolinManger instantiation.
    The rest of the params are passed to nicegui.ui.run()
    native -> native
    auto_open_browser -> show
    local_only -> sets host to 127.0.0.1 else 0.0.0.0
    reconnect_timeout -> reconnect_timeout
    port -> port
    kwargs passes through other options
    '''
    app_manager.guardrail_registry.register_manager('tool approval', ConfirmToolGuardrail)
    _ = ChatView(app_manager if app_manager else PangolinManager())

    ui.run(
        title="Pangolin Desktop",
        favicon=Path(__file__).parent.joinpath('icon.ico'),
        native=native, 
        reconnect_timeout=reconnect_timeout,
        host='127.0.0.1' if local_only else '0.0.0.0',
        port=port,
        show=auto_open_browser,
        **kwargs)