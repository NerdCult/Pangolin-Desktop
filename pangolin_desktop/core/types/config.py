# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from dataclasses import dataclass
from dataclasses_json import dataclass_json
from typing import Any

@dataclass_json
@dataclass
class Config:
    name: str
    api: str
    url: str 
    key: str 
    model: str 
    system_prompt: str
    api_kwargs: str
    max_tokens: int 
    max_rounds: int 
    memory_manager_name: str
    memory_manager_args: dict 
    skill_manager_name: str
    skill_manager_args: dict 
    toolbox_name: str 
    toolbox_args: dict 
    guardrail_name: str 
    guardrail_args: dict 