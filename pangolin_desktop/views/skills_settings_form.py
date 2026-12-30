# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui
from uuid import uuid1
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config
from .inform_dialog import InformDialog

LOGGER = logging.getLogger(__name__)

class SkillsSettingsForm():
    def __init__(self, app_manager: PangolinManager, config: Config, rebuild: callable):
        self._app_manager = app_manager
        self._config = config
        self._column = ui.column().classes('settings-column skills-settings-column').props('id=skill-settings-column')

        with self._column:
            LOGGER.info('creating Skill Manager settings view')
    #### skill manager selection
            def skill_changed(value):
                LOGGER.info(f'{value.value} skill manager selected')
                self._config.skill_manager_name = value.value
                rebuild()
            params, doc_str = self._app_manager.skills_init_args(self._config.skill_manager_name)
            if self._config.skill_manager_name not in self._app_manager.available_skills_managers():
                first = self._app_manager.available_skills_managers()[0]
                ui.notification(f'{self._config.skill_manager_name} not in available skill managers {first}', close_button=True)
                self._config.skill_manager_name = first
                
                
            ui.select(options=self._app_manager.available_skills_managers(), label='skill manager', value= self._config.skill_manager_name, clearable=False).classes('param-input skills-select').on_value_change(skill_changed).props('id=skill-select')
            
            inform_dialog = InformDialog('```\nSELECTED MANAGER INIT DOC STRING: \n' + doc_str + '\n```'  if doc_str else '')
            ui.button(text=None, on_click=inform_dialog.open).props('flat id=skills-inform-btn').classes('pd-button skills-inform-btn')
            
    #### dynamically create inputs for params ####
            def update_args(name, value):
                LOGGER.debug(f'updating skill manager arg {name} {value}')
                self._config.skill_manager_args[name] = value

            LOGGER.debug(f'{len(params)} params found')
            for param in params:
                name = param[0]
                LOGGER.debug(f'param {name}')
                if name not in self._config.skill_manager_args.keys():
                    default = param[1] or ''
                    ann= param[2]
                    if not default or default == '':
                        if 'uuid' in str(ann):
                            default = str(uuid1())
                    if 'Path' in str(ann):
                        default = str(default)
                    self._config.skill_manager_args[name] = default

                ui.input(label=param[0], value=self._config.skill_manager_args[name] ).classes('param-input').on('keydown.enter', lambda e, n=name: update_args(n, e.sender.value)).on('blur',  lambda e, n=name: update_args(n, e.sender.value))

