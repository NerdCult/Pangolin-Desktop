# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from .views.chat_view import ChatView
from .controllers.pangolin_agent_controller import PangolinAgentController
from .controllers.memory_manager_controller import MemoryManagerController
from .controllers.skill_manager_controller import SkillManagerController
from .controllers.toolbox_controller import ToolboxController
from .config.pangolin_config import PangolinConfig

def run() -> None:
    agent_controller = PangolinAgentController()
    memory_controller = MemoryManagerController()
    skills_controller = SkillManagerController()
    toolbox_controller = ToolboxController()
    config = PangolinConfig(agent_controller, memory_controller, skills_controller, toolbox_controller)
    _ = ChatView(config)

    ui.run(native=True, title="Pangolin Desktop")