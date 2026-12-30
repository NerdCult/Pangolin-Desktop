# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui
from pathlib import Path
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config
from .api_settings_form import ApiSettingsForm
from .memory_settings_form import MemorySettingsForm
from .skills_settings_form import SkillsSettingsForm
from .toolbox_settings_form import ToolboxSettingsForm
from .guardrail_settings_form import GuardrailSettingsForm
from .confirm_dialog import ConfirmDialog
from .choices_dialog import ChoicesDialog

LOGGER = logging.getLogger(__name__)

class SettingsView():
    ''' main settings view for loading, saving, and applying session configurations'''
    def __init__(self, app_manager: PangolinManager, load_config: callable):
        self._save_path = Path.cwd().joinpath(f'sessions')
        self._save_path.mkdir(parents=True, exist_ok=True)
        self._app_manager = app_manager
        self._load_config = load_config
        self._config_tabs = None
        self._config_tabs_selection = 'api'
        self.first_run = True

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
                        ui.button(None, on_click=self.show_config_files).props('flat id=load-config-btn').classes('pd-button load-button') 
                        ui.button(None, on_click=self.save_button_handler).props('flat id=save-config-btn').classes('pd-button save-button') 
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
        self.read_config(None)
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
            self.save_config('last_used')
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
                ApiSettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('memory').props('id=memory-tab-panel').classes('pd-tab-panel memory-tab-panel'):
                MemorySettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('skills').props('id=skills-tab-panel').classes('pd-tab-panel skill-tab-panel'):
                SkillsSettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('toolbox').props('id=toolbox-tab-panel').classes('pd-tab-panel toolbox-tab-panel'):
                ToolboxSettingsForm(self._app_manager, self._config, self.rebuild_form)
            with ui.tab_panel('guardrail').props('id=guardrail-tab-panel').classes('pd-tab-panel guardrail-tab-panel'):
                GuardrailSettingsForm(self._app_manager, self._config, self.rebuild_form)

    def save_config(self, name: str = ''):
        '''
        save the currently viewed config
        name: used for the visible name of the config or if '' use the config name
        '''
        LOGGER.info(f'saving config {name}')
        config_name = name if name != '' else self._config.name
        with open(self._save_path.joinpath(f'{config_name}.json'), mode='w') as config_file:
            config_file.write(self._config.to_json())
        ui.notification(f'{self._config.name} saved successfully {f'as {name}' if name != self._config.name and name != '' else ''}', close_button=True)

    def save_button_handler(self):
        '''
        handle the save button click event
        check if the file already exists and confirm overwrite
        '''
        LOGGER.debug('save button handler')
        if Path(self._save_path).joinpath(f'{self._config.name}.json').exists():
            LOGGER.debug('save file exists, confirmin overwrite')
            def on_yes():
                self.save_config()
            def on_no():
                return
            confirmDialog = ConfirmDialog(f'Config "{self._config.name}" already exists. Do you want to overwrite?', on_yes=on_yes, on_no=on_no)
            confirmDialog.open()
        else:
            self.save_config(self._config.name)

    def show_config_files(self):
        '''
        open dialog to let the user select a config to load one of the saved configs
        '''
        LOGGER.debug('show config files')
        configs = [f.stem for f in Path(self._save_path).iterdir() if f.is_file() and f.stem != 'last_used']
        def on_confirm(choice: str):
            self.read_config(Path(self._save_path).joinpath(f'{choice}.json'))
        def on_cancel():
            pass
        def on_delete(choice: str):
            Path(self._save_path).joinpath(f'{choice}.json').unlink(missing_ok=True)
        choicesDialog = ChoicesDialog(configs, on_confirm=on_confirm, on_cancel=on_cancel, on_delete_choice=on_delete, label='Select a session configuration:')
        choicesDialog.open()

    def read_config(self, path):
        '''
        read the config file at path
        '''
        LOGGER.info(f'read config {path}')
        if not path:
            path = Path(self._save_path).joinpath('last_used.json')
        if path.exists():
            with open(path, mode='r') as config_file:
                self._config = Config.from_json(config_file.read())
        else:
            self._config = Config(
                name='default',
                api='',
                url='',
                key='',
                model='',
                system_prompt='',
                api_kwargs='{}',
                max_tokens=8000,
                max_rounds=10,
                memory_manager_name='',
                memory_manager_args={},
                skill_manager_name='',
                skill_manager_args={},
                toolbox_name='',
                toolbox_args={},
                guardrail_name='',
                guardrail_args={}
            )
        self.rebuild_form()
