from typing import Literal, Optional

from pydantic import BaseModel, Field

# The 19 visualizer topics; keep in sync with
# backend/services/visualizer_service.py TOPICS (tests assert the match).
VisualizerTopic = Literal[
    "array",
    "linked-list",
    "stack",
    "queue",
    "stack-queue-implementation",
    "circular-queue",
    "priority-queue",
    "infix-prefix-postfix",
    "tree-types",
    "binary-tree",
    "tree-traversal",
    "bst",
    "graph",
    "mst",
    "dijkstra",
    "dijkstra-mst",
    "hashing",
    "sorting",
    "searching",
]


class SessionCreate(BaseModel):
    topic: VisualizerTopic
    operations: int = Field(default=0, ge=0)
    state: dict = Field(default_factory=dict)


class SessionOut(BaseModel):
    id: int
    user_id: int
    topic: str
    operations: int
    state: dict
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
