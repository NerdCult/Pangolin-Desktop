# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Protocol
from pangolin_agent.core.interfaces import Guardrail
from pangolin_agent.core.types import GuardrailEvent

class DesktopGuardrail(Guardrail, Protocol):
    def set_event_handler(self, handler: callable[[GuardrailEvent, callable, callable]]) -> None:...