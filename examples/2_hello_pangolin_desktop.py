# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import os
from pathlib import Path
from pangolin_desktop.pd_view import run_pangolin_desktop
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_desktop.guardrail.confirm_tool_guardrail import ConfirmToolGuardrail

def run() -> None:
    '''
    create the App Manger instance to be able to set your own components and keys.
    run_pangolin_desktop can be called with no app_manager if you do not want to set you're own components or keys
    '''
    app_manager = PangolinManager()
    '''
    register your own implemenations of Pangolin Agent components.
    '''
    # app_manager.runtime_registry.register_provider('my api', MyProviderClass, MyRuntimefactory)
    # app_manager.memory_registry.register_manager('my memory manager', MyMemoryManager)
    # app_manager.skills_registry.register_manager('my skill manager', MySkillManager)
    # app_manager.toolbox_registry.register_manager('my toolbox', MyToolbox)
    
    # add this guardrail to have the option to require tool use confirmation for a user set list of tools
    app_manager.guardrail_registry.register_manager('confirm tool use', ConfirmToolGuardrail)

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

    '''
    launch the Pangolin Desktop Application or create your own view that attaches to the app manager
    '''
    run_pangolin_desktop(app_manager=app_manager)

if __name__ in {"__main__", "__mp_main__"}:
    '''
    Set the working directory. Pangolin Desktop will create support folders and files in the current working directory, and the underlying Pangolin Agent components may search for ./tools, ./skills, and ./db folders. 
    '''
    os.chdir(Path(__file__).parent)
    run()