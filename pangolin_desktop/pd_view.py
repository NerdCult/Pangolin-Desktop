# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import shutil
from nicegui import ui
from pathlib import Path
from .views.chat_view import ChatView
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager

def run_pangolin_desktop(
        app_manager: PangolinManager | None = None,
        title: str = 'Pangolin Desktop',
        storage_secret: str = 'my-strong-storage-secret',
        local_only: bool = True, 
        reconnect_timeout: int = 30,
        port: int = 8080,
        reload: bool = False,
        **kwargs):
    '''
    Assigns app_manager to the Pangolin Desktop ChatView or a default PangolinManager instantiation.
    The rest of the params are passed to nicegui.ui.run()
    title -> title
    storage_secret -> storage_secret (allows the app to store user/connection specific settings like the TTS voice which is browser specific)
    local_only -> sets host to 127.0.0.1 else 0.0.0.0
    reconnect_timeout -> reconnect_timeout
    port -> port
    reload -> reload False allows tool creation and file write without reloading, True will reload on file changes which is nice if you are modifying the source code
    kwargs passes through other ui.run options
    '''
    _ = ChatView(app_manager if app_manager else PangolinManager())

    # use library icon if local icon.ico doesn't exist
    icon = Path.cwd().joinpath('icon.ico') if Path.cwd().joinpath('icon.ico').exists() else Path(__file__).parent.joinpath('views').joinpath('icon.ico')
        
    ui.run(
        title=title,
        favicon=icon,
        reconnect_timeout=reconnect_timeout,
        host='127.0.0.1' if local_only else '0.0.0.0',
        port=port,
        reload=reload,
        storage_secret=storage_secret, #required for storing the TTS voice selection on the client browser side.
        **kwargs)
