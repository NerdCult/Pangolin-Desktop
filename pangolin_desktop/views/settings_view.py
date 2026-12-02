# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from ..core.interfaces.desktop_config import DesktopConfig
from .api_settings_form import ApiSettingsForm
from .memory_settings_form import MemorySettingsForm
from .skills_settings_form import SkillsSettingsForm
from .toolbox_settings_form import ToolboxSettingsForm

class SettingsView():
    def __init__(self, config: DesktopConfig, reload_chat: callable):
        self.dialog = ui.dialog().props('persistent').style('background:#2d3748;color:#f9fafb;border-radius:0.5rem')
        self.config = config
        self._reload_chat = reload_chat
        self._config_tabs = None
        self._config_tabs_selection = 'api'
        self.rebuild_form()

    def rebuild_form(self):
        self.dialog.clear()
        with self.dialog:
            self._build_agent_config_tab()

            with ui.row().classes('justify-end w-full mt-4'):
                    ui.button('Load').props('flat') 
                    ui.button('Save').props('flat') 
                    ui.button('Apply', on_click=self.apply).props('flat') 
                    ui.button('Close', on_click=self.dialog.close).props('flat') 

        self._config_tabs.set_value(self._config_tabs_selection)
        self._config_tabs.on_value_change(self._set_config_tabs_selection)

    def open(self):
        self.dialog.open()

    def close(self):
        self.dialog.close()

    def apply(self):
        try:
            self.config.make_runtime()
            self._reload_chat()
            self.dialog.close()
        except Exception as e:
            ui.notification(e, color='red')

    def _set_config_tabs_selection(self, value):
        self._config_tabs_selection = value.value

    def _build_agent_config_tab(self):
        self._config_tabs = ui.tabs()
        with self._config_tabs:
            ui.tab(label='API', name='api')
            ui.tab(label='Memory', name='memory')
            ui.tab(label='Skills', name='skills')
            ui.tab(label='Toolbox', name='toolbox')
            ui.tab(label='Guardrail', name='guardrail')

        with ui.tab_panels(self._config_tabs).classes('w-full h-[80%] grow'):
            with ui.tab_panel('api'):
                ApiSettingsForm(self.config, self.rebuild_form)
            with ui.tab_panel('memory'):
                MemorySettingsForm(self.config, self.rebuild_form)
            with ui.tab_panel('skills'):
                SkillsSettingsForm(self.config, self.rebuild_form)
            with ui.tab_panel('toolbox'):
                ToolboxSettingsForm(self.config, self.rebuild_form)

