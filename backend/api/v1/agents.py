"""Agents Builder API endpoints."""

from fastapi import APIRouter, HTTPException, Query

from core.models import (
    Response,
    AgentRequest,
    AgentDetailResponse,
    AgentUpdate,
    AgentsListResponse,
    RunRequest,
)
from services.agents_service import agent_service
from strands.types.content import ContentBlock

import time

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post("", response_model=AgentDetailResponse, status_code=201)
async def create_agent(agent_request: AgentRequest):
    """Create a new agent."""
    try:
        agent = agent_service.create_agent(agent_request)
        return agent
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=AgentsListResponse)
async def list_agents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: str = Query(None),
):
    """List all agents with pagination and search."""
    try:
        agents, total = agent_service.list_agents(skip, limit, search)
        return AgentsListResponse(agents=agents, total=total, skip=skip, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{agent_id}", response_model=AgentDetailResponse)
async def get_agent(agent_id: str):
    """Get a specific agent by ID."""
    agent = agent_service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.put("/{agent_id}", response_model=AgentDetailResponse)
async def update_agent(agent_id: str, agent_update: AgentUpdate):
    """Update an agent."""
    agent = agent_service.update_agent(agent_id, agent_update)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.delete("/{agent_id}", response_model=Response)
async def delete_agent(agent_id: str):
    """Delete an agent (soft delete)."""
    success = agent_service.delete_agent(agent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Agent not found")
    return Response(success=True, message="Agent deleted successfully")


@router.post("/{agent_id}/compile", response_model=Response)
async def compile_agent(agent_id: str):
    """Compile an agent."""
    try:
        start_time = time.time()
        success, _ = agent_service.compile_agent(agent_id)
        if not success:
            raise HTTPException(status_code=404, detail="Agent not found")
        end_time = time.time()
        compilation_time = end_time - start_time
        return Response(
            success=True,
            message=f"Agent compiled successfully in {compilation_time:.2f} seconds",
        )
    except ValueError as e:
        # Invalid agent configuration
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Unexpected error during compilation
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{agent_id}/run")
async def run_agent(agent_id: str, run_request: RunRequest):
    """Run an agent."""
    try:
        success, graph = agent_service.compile_agent(agent_id)
        if not success:
            raise HTTPException(status_code=404, detail="Agent not found")
        else:
            query = run_request.query
            state = run_request.state
            streaming_mode = run_request.stream
            content_blocks = [
                ContentBlock(text=query),
            ]
        async for event in graph.stream_async(content_blocks):
            # Track node execution
            if event.get("type") == "multiagent_node_start":
                print(f"🔄 Node {event['node_id']} starting")
                if streaming_mode != "disabled":
                    yield event

            # Monitor agent events within nodes
            elif event.get("type") == "multiagent_node_stream":
                inner_event = event["event"]
                if "data" in inner_event:
                    print(inner_event["data"], end="")
                    if streaming_mode == "token":
                        yield event

            # Track node completion
            elif event.get("type") == "multiagent_node_stop":
                node_result = event["node_result"]
                print(
                    f"\n✅ Node {event['node_id']} completed in {node_result.execution_time}ms"
                )
                if streaming_mode != "disabled":
                    yield event

            # Get final result
            elif event.get("type") == "multiagent_result":
                result = event["result"]
                print(f"Graph completed {result}")
                yield event

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
