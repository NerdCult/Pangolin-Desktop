# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Protocol, Any

class ComponentRegistry(Protocol):
    ''' base protocol for registering and providing components '''
    def register_manager(self, name, manager: Any):...

    @property
    def available_managers(self) -> list[str]:...
    ''' provide the list of the managers available '''

    def get_manager_constructor_params(self, name: str) -> list:...
    ''' provide the args for the specified managers constructor '''

    def get_manager(self, name: str, *args) -> Any:...
    ''' call the specified manager constructor with the provided args'''