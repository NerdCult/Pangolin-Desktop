#Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from typing import Protocol
from pangolin_agent.messages import AgentMessage

class DesktopView(Protocol):
    ''' UI contract for the desktop front-end '''
    def add_message(self, message: AgentMessage) -> None: ...
    def set_on_send(self, handler: callable) -> None: ...
    def set_on_interrupt(self, handler: callable) -> None: ...