
import logging
from pathlib import Path
from pangolin_app_core.core.types.config import Config

LOGGER = logging.getLogger(__name__)

class ConfigHelper:
    def __init__(self, configs_folder: Path):
        configs_folder.mkdir(exist_ok=True)
        self._configs_path = configs_folder
        self._config_names = []
        self.reload_configs()

    def reload_configs(self):
        LOGGER.debug('reloading configs')
        self._config_names = [f.stem for f in Path(self._configs_path).iterdir() if f.is_file() and f.stem != 'last_used']

    def get_config_names(self):
        LOGGER.debug('getting config names')
        return self._config_names

    def config_exists(self, name: str):
        LOGGER.debug(f'checking for config {name}')
        return self._configs_path.joinpath(name + '.json').exists()

    def save_config(self, name: str = ''):
        '''
        save the currently viewed config
        name: used for the visible name of the config or if '' use the config name
        '''
        LOGGER.info(f'saving config {name}')
        config_name = name if name != '' else self._config.name
        with open(self._configs_path.joinpath(f'{config_name}.json'), mode='w') as config_file:
            config_file.write(self._config.to_json())

    def read_config(self, name):
        '''
        read the config file at path
        '''
        LOGGER.info(f'read config {name}')
        path = self._configs_path.joinpath(name + '.json')
        if not path:
            path = Path(self._save_path).joinpath('last_used.json')
        if path.exists():
            with open(path, mode='r') as config_file:
                return Config.from_json(config_file.read())
        else:
            return Config(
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