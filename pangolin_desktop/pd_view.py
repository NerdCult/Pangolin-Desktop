# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from pathlib import Path
from .views.chat_view import ChatView
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager

def run_pangolin_desktop(
        app_manager: PangolinManager | None = None,
        local_only: bool = True, 
        reconnect_timeout: int = 30,
        port: int = 8080,
        reload: bool = False,
        **kwargs):
    '''
    Assigns app_manager to the Pangolin Desktop ChatView or a default PangolinManager instantiation.
    The rest of the params are passed to nicegui.ui.run()
    local_only -> sets host to 127.0.0.1 else 0.0.0.0
    reconnect_timeout -> reconnect_timeout
    port -> port
    kwargs passes through other options
    '''
    _ = ChatView(app_manager if app_manager else PangolinManager())

    ui.run(
        title="Pangolin Desktop",
        favicon=Path('./icon.ico'),
        reconnect_timeout=reconnect_timeout,
        host='127.0.0.1' if local_only else '0.0.0.0',
        port=port,
        reload=reload,
        storage_secret='my-strong-storage-secret', #required for storing the TTS voice selection on the client browser side.
        **kwargs)