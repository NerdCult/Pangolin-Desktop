# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
import os
from pathlib import Path

from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_desktop.pd_view import run_pangolin_desktop

logging.basicConfig(
    filename='pangolin.log',
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    filemode='w',
)

# Keep logging alive some libraries call logging shutdown
logging.shutdown = lambda *args, **kwargs: None

def run() -> None:
    app_manager = PangolinManager()

    # Register your own Pangolin Agent components:
    # app_manager.runtime_registry.register_provider('my-api', MyProvider, MyFactory)
    # app_manager.memory_registry.register_manager('my-memory', MyMemoryManager)
    # app_manager.skills_registry.register_manager('my-skills', MySkillManager)
    # app_manager.toolbox_registry.register_manager('my-toolbox', MyToolbox)
    # app_manager.guardrail_registry.register_manager('my-guardrail', MyGuardrail)

    # Register API keys (string, env var, or file):
    # app_manager.key_registry.register_key('openai', 'string', 'sk-...')
    # app_manager.key_registry.register_key('anthropic', 'env_var', 'ANTHROPIC_API_KEY')
    # app_manager.key_registry.register_key('gemini', 'file', './gemini.key')

    run_pangolin_desktop(app_manager=app_manager)

if __name__ in {"__main__", "__mp_main__"}:
    os.chdir(Path(__file__).parent)
    run()