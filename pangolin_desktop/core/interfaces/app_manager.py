# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Protocol
from ..types.config import Config
from pangolin_agent.core.interfaces.agent_runtime import AgentRuntime

class AppManager(Protocol):
    ''' main Protocol for managing component registries and for providing the agent runtime'''
    def available_apis(self) -> list[str]:...
    ''' list of the api options registerd to the runtime registry'''

    def available_models(self, api_name: str, key: str) -> list[str]: ...
    ''' if the api, url, and key are configured correctly this will return the api provided model list '''

    def available_keys(self) -> list[str]: ...
    ''' the list of available keys by friendly name registered to the KeyRegistry'''

    def runtime_factory_args(self, api_name: str) -> list[tuple]: ...
    ''' the args for the specified api's runtime factory (typically the same but cases exist like Gemini not needing a url)'''

    def available_memory_managers(self) -> list[str]: ...
    ''' the list of memory manager options registered to the MemoryManagerRegistry'''
    def memory_init_args(self, memory_manager_name: str) -> dict: ...
    ''' the args for the specified memory manager'''
    
    def available_skills_managers(self) -> list[str]: ...
    ''' the list of skill manager options registed to the SkillManagerRegistry '''
    def skills_init_args(self, skill_manager_name: str) -> dict: ...
    ''' the args for the specified skill manager '''
    
    def available_toolbox_managers(self) -> list[str]: ...
    ''' the list of toolbox options registered to the ToolboxRegistry'''
    def toolbox_init_args(self, toolbox_name: str) -> dict: ...
    ''' the args for the specified toolbox'''

    def make_runtime(self, config: Config) -> AgentRuntime: ...
    ''' create the agent runtime from the provided config '''
    