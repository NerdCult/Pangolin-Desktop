# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui
from pathlib import Path
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config

from pangolin_desktop.utils.config_helper import ConfigHelper
from .api_settings_form import ApiSettingsForm
from .memory_settings_form import MemorySettingsForm
from .skills_settings_form import SkillsSettingsForm
from .toolbox_settings_form import ToolboxSettingsForm
from .guardrail_settings_form import GuardrailSettingsForm

LOGGER = logging.getLogger(__name__)

class SettingsView():
    ''' main settings view for loading, saving, and applying session configurations'''
    def __init__(self, app_manager: PangolinManager, config_helper : ConfigHelper, load_config: callable):
        self._save_path = Path.cwd().joinpath(f'sessions')
        self._save_path.mkdir(parents=True, exist_ok=True)
        self._config_helper = config_helper
        self._app_manager = app_manager
        self._load_config = load_config
        self._config_tabs = None
        self._config_tabs_selection = 'api'
        self.first_run = True
        self._config = None

        self.dialog = ui.dialog().props('persistent id=settings-dialog').classes('pd-dialog settings-dialog')

    def rebuild_form(self):
        '''
        clear the dialog and generate the view from the current config
        '''
        LOGGER.info('rebuilding settings view')
        self.dialog.clear()
        with self.dialog:
            with ui.column().classes('settings-main-column').props('id=settings-main-column'):
                self._build_agent_config_tab()
    
                with ui.row().classes('settings-buttons-row').props('id=settings-btn-row'): 
                    ui.button(None, on_click=self.apply).props('flat id=apply-config-btn').classes('pd-button apply-button') 
                    if not self.first_run:
                        ui.button(None, on_click=self.dialog.close).props('flat id=close-settings-btn').classes('pd-button close-settings-button') 

        self._config_tabs.set_value(self._config_tabs_selection)
        self._config_tabs.on_value_change(self._set_config_tabs_selection)

    def _set_config_tabs_selection(self, value):
        '''
        track the current tab so it stays when redrawing the dialog
        '''
        LOGGER.info(f'settings tab selected {value.value}')
        self._config_tabs_selection = value.value

    def open(self):
        '''
        load the last_used/current config
        build the dialog and open it
        '''
        LOGGER.info('openning settings view')
        if not self._config:
            if len(self._config_helper.get_config_names()) >  0:
                self.load_config(self._config_helper.read_config(self._config_helper.get_config_names()[0]))
            else:
                self.load_config(self._config_helper.read_config(''))
        self.rebuild_form()
        self.dialog.open()

    def close(self):
        '''
        close the dialog
        '''
        LOGGER.info('closing settings view')
        self.dialog.close()

    def apply(self):
        '''
        use the chat view callback to tell the chat view to create a session from the currently viewed config and connect to it.
        save the currently viewed config as last_used and close the config
        '''
        LOGGER.info('applying config')
        try:
            self._load_config(self._config)
            self.save_config(self._config.name)
            self.save_config('_last_used')
            self.first_run = False
            self.dialog.close()
        except Exception as e:
            ui.notification(e, color='red', close_button=True)

    def _build_agent_config_tab(self):
        '''
        build the dialog tabs
        '''
        LOGGER.info('building settings tabs')
        self._config_tabs = ui.tabs().classes('pd-tabs').props('id=settings-tabs')
        with self._config_tabs:
            ui.tab(label='API', name='api').props('id=api-tab').classes('pd-tab api-tab')
            ui.tab(label='Memory', name='memory').props('id=memory-tab').classes('pd-tab memory-tab')
            ui.tab(label='Skills', name='skills').props('id=skills-tab').classes('pd-tab skill-tab')
            ui.tab(label='Toolbox', name='toolbox').props('id=toolbox-tab').classes('pd-tab toolbox-tab')
            ui.tab(label='Guardrail', name='guardrail').props('id=guardrail-tab').classes('pd-tab guardrail-tab')

        with ui.tab_panels(self._config_tabs).classes('settings-tab-panels'):
            with ui.tab_panel('api').props('id=api-tab-panel').classes('pd-tab-panel api-tab-panel'):
                ApiSettingsForm(self._app_manager, self._config_helper,  self._config, self.load_config, self.rebuild_form)
            with ui.tab_panel('memory').props('id=memory-tab-panel').classes('pd-tab-panel memory-tab-panel'):
                MemorySettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('skills').props('id=skills-tab-panel').classes('pd-tab-panel skill-tab-panel'):
                SkillsSettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('toolbox').props('id=toolbox-tab-panel').classes('pd-tab-panel toolbox-tab-panel'):
                ToolboxSettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('guardrail').props('id=guardrail-tab-panel').classes('pd-tab-panel guardrail-tab-panel'):
                GuardrailSettingsForm(self._app_manager, self._config, self.rebuild_form)

    def load_config(self, config: Config):
        self._config = config
        self.rebuild_form()
