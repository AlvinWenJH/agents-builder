"""Agent service for CRUD operations."""

from datetime import datetime
from typing import Optional, Any
from pymongo import ReturnDocument
from bson import ObjectId

from core.models import AgentRequest, AgentDetailResponse, AgentResponse, AgentUpdate
from services.database import db
from services.graph_builder_service import GraphBuilderService


class AgentService:
    """Service for managing agents."""

    collection_name = "agents"

    @classmethod
    def get_collection(cls):
        """Get agents collection."""
        return db.get_database()[cls.collection_name]

    @classmethod
    def create_agent(cls, agent_request: AgentRequest) -> AgentDetailResponse:
        """Create a new agent."""
        now = datetime.utcnow()
        agent_dict = agent_request.model_dump()
        agent_dict.update(
            {
                "configuration": {},
                "created_at": now,
                "updated_at": now,
                "is_deleted": False,
            }
        )

        collection = cls.get_collection()
        result = collection.insert_one(agent_dict)

        agent_dict["id"] = str(result.inserted_id)
        agent_dict.pop("_id", None)

        return AgentDetailResponse(**agent_dict)

    @classmethod
    def get_agent(cls, agent_id: str) -> Optional[AgentDetailResponse]:
        """Get agent by ID."""
        try:
            collection = cls.get_collection()
            agent = collection.find_one(
                {"_id": ObjectId(agent_id), "is_deleted": False}
            )

            if agent:
                agent["id"] = str(agent["_id"])
                agent.pop("_id")
                return AgentDetailResponse(**agent)
            return None
        except Exception:
            return None

    @classmethod
    def list_agents(
        cls, skip: int = 0, limit: int = 100, search: Optional[str] = None
    ) -> tuple[list[AgentResponse], int]:
        """List agents with pagination and search."""
        collection = cls.get_collection()

        # Build query
        query = {"is_deleted": False}
        if search:
            query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
            ]

        # Get total count
        total = collection.count_documents(query)

        # Get agents
        cursor = collection.find(query).skip(skip).limit(limit).sort("created_at", -1)
        agents = []

        for agent in cursor:
            agent["id"] = str(agent["_id"])
            agent.pop("_id")
            agents.append(AgentResponse(**agent))

        return agents, total

    @classmethod
    def update_agent(
        cls, agent_id: str, agent_update: AgentUpdate
    ) -> Optional[AgentDetailResponse]:
        """Update an agent."""
        try:
            collection = cls.get_collection()

            # Get update data (only non-None fields)
            update_data = agent_update.model_dump(exclude_unset=True)
            if not update_data:
                return cls.get_agent(agent_id)

            update_data["updated_at"] = datetime.utcnow()

            result = collection.find_one_and_update(
                {"_id": ObjectId(agent_id), "is_deleted": False},
                {"$set": update_data},
                return_document=ReturnDocument.AFTER,
            )

            if result:
                result["id"] = str(result["_id"])
                result.pop("_id")
                return AgentDetailResponse(**result)
            return None
        except Exception:
            return None

    @classmethod
    def delete_agent(cls, agent_id: str) -> bool:
        """Soft delete an agent."""
        try:
            collection = cls.get_collection()
            result = collection.update_one(
                {"_id": ObjectId(agent_id)},
                {"$set": {"is_deleted": True, "updated_at": datetime.utcnow()}},
            )
            return result.modified_count > 0
        except Exception:
            return False

    @classmethod
    def compile_agent(cls, agent_id: str) -> tuple[bool, Any]:
        """Compile Agent.

        Returns True when the agent exists and the graph builds successfully.
        Returns False when the agent is not found.
        Other exceptions are propagated to the caller.
        """
        collection = cls.get_collection()
        agent = collection.find_one({"_id": ObjectId(agent_id), "is_deleted": False})
        if not agent:
            return False

        agent["id"] = str(agent["_id"])
        agent_configuration = agent["configuration"]
        if not agent_configuration:
            raise ValueError("Agent configuration is empty")
        graph_builder_service = GraphBuilderService(agent_configuration)
        # build_graph() will raise ValueError on invalid config; let it propagate
        graph = graph_builder_service.build_graph()
        return True, graph


# Singleton instance
agent_service = AgentService()
