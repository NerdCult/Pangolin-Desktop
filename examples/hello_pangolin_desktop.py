# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import os
from nicegui import ui
from pangolin_desktop.views.chat_view import ChatView
from pangolin_desktop.app_managers.pangolin_manager import PangolinManager

def run() -> None:
    app_manager = PangolinManager()
    '''
    register your own implemenations of Pangolin Agent components.
    '''
    # app_manager.runtime_registry.register_provider('my api', MyProviderClass, MyRuntimefactory)
    # app_manager.memory_registry.register_manager('my memory manager', MyMemoryManager)
    # app_manager.skills_registry.register_manager('my skill manager', MySkillManager)
    # app_manager.toolbox_registry.register_manager('my toolbox', MyToolbox)

    '''
    3 options are available in the built-in Key Registry (string, environment variable, file)
    the default key registry automatically registers 'no key', 'string', 'no_key' for local endpoints that don't require a real key but need a placeholder
    '''
    '''
    provide a key directly in your start up script as a plain string value
    '''
    # app_manager.key_registry.register_key('openai', 'string', 'my key')
    '''
    set your env var key in python
    os.environ['ANTHROPIC'] = 'my anthropic key' 
    or
    use a command line instruction
    '''
    # app_manager.key_registry.register_key('anthropic', 'env_var', 'ANTHROPIC')
    '''
    save your key to file and provide the path to the file
    '''
    # app_manager.key_registry.register_key('gemini', 'file', './gemini')

    # create the view (alternatively create your own view that interacts with the AppManager Protocol)
    _ = ChatView(app_manager=app_manager, dark_mode=True)

    ui.run(native=True, title="Pangolin Desktop")
    ''' optional settings
    reconnect_timeout=30,
    host='0.0.0.0',
    port=8080,
    show=False)
    '''

if __name__ in {"__main__", "__mp_main__"}:
    run()