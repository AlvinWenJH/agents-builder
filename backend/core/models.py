"""Pydantic models for the application."""

from datetime import datetime
from typing import Optional, Any, Literal
from pydantic import BaseModel, Field


class Response(BaseModel):
    """Response model for API endpoints."""

    success: bool = Field(default=True, description="Success status")
    message: Optional[str] = Field(None, description="Response message")
    data: Optional[dict[str, Any]] = Field(None, description="Response data")


class AgentRequest(BaseModel):
    """Agent request model."""

    name: str = Field(..., description="Agent name")
    description: Optional[str] = Field(None, description="Agent description")


class RunRequest(BaseModel):
    """Run request model."""

    query: str = Field(..., description="Query for the agent")
    stream: Literal["disabled", "node", "token"] = Field(..., description="Stream type")
    state: dict = Field(default_factory=dict, description="Agent state")


class AgentDetailResponse(BaseModel):
    """Agent response model with metadata."""

    id: str = Field(..., description="Agent ID")
    name: str
    description: Optional[str] = None
    configuration: dict[str, Any] = Field(
        default_factory=dict, description="Agent configuration parameters"
    )
    created_at: datetime
    updated_at: datetime
    is_deleted: bool = False


class AgentResponse(BaseModel):
    """Agent response model with metadata."""

    id: str = Field(..., description="Agent ID")
    name: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    is_deleted: bool = False


class AgentUpdate(BaseModel):
    """Model for updating an agent."""

    name: Optional[str] = None
    description: Optional[str] = None
    configuration: Optional[dict[str, Any]] = None
    is_deleted: Optional[bool] = None


class AgentsListResponse(BaseModel):
    """Response model for listing agents."""

    agents: list[AgentResponse]
    total: int
    skip: int
    limit: int


class Agent(BaseModel):
    """Agent model."""

    name: str = Field(..., description="Agent name")
    description: Optional[str] = Field(None, description="Agent description")
    model: Optional[int] = Field(None, description="Agent model index from models")
    system_prompt: Optional[str] = Field(None, description="Agent system prompt")
    skills: list[str] = Field(default_factory=list, description="List of agent skills")


class Model(BaseModel):
    """LLM model."""

    model_id: str = Field(..., description="Model ID")
    params: Optional[dict[str, Any]] = Field(None, description="Model parameters")


class Handoff(BaseModel):
    """Handoff model."""

    from_agent: str = Field(..., description="From agent name")
    to_agent: str = Field(..., description="To agent name")


class AgentsConfig(BaseModel):
    """Agent configuration model."""

    models: list[Model] = Field(default_factory=list, description="List of models")
    agents: list[Agent] = Field(default_factory=list, description="List of agents")
    handoffs: list[Handoff] = Field(
        default_factory=list, description="List of handoffs"
    )
    entry_point: str = Field(..., description="Entry point agent name")
    max_node_execution: int = Field(
        default=20, description="Maximum number of node executions"
    )
    max_execution_timeout: int = Field(
        default=300, description="Maximum execution timeout in seconds"
    )
    reset_on_revisit: bool = Field(
        default=False, description="Reset agent state on revisit"
    )
