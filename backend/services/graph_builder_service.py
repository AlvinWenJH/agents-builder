from core.models import AgentsConfig
from core.settings import settings

from strands import Agent
from strands.models.litellm import LiteLLMModel
from strands.multiagent import GraphBuilder, Graph

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GraphBuilderService:
    """Graph builder service."""

    def __init__(self, config: dict):
        """Initialize graph builder with agent config."""
        self.agent_config = AgentsConfig(**config)
        self._validate_agent_config()

    def _validate_agent_config(self):
        """Validate agent config."""
        if not isinstance(self.agent_config, AgentsConfig):
            try:
                self.agent_config = AgentsConfig(**self.agent_config)  # type: ignore[arg-type]
            except Exception:
                raise ValueError("Agent config must be a valid AgentsConfig object")

        if not self.agent_config.models:
            raise ValueError("Agent config must have at least one model")
        if not self.agent_config.agents:
            raise ValueError("Agent config must have at least one agent")
        else:
            if len(self.agent_config.agents) > 2:
                if not self.agent_config.handoffs:
                    raise ValueError("Multi Agents must have at least one handoff")

        agent_names = {a.name for a in self.agent_config.agents}
        if self.agent_config.handoffs:
            for h in self.agent_config.handoffs:
                if h.from_agent not in agent_names:
                    raise ValueError("Handoff from_agent must exist in agents list")
                if h.to_agent not in agent_names:
                    raise ValueError("Handoff to_agent must exist in agents list")

        models_len = len(self.agent_config.models)
        for a in self.agent_config.agents:
            if a.model is not None:
                if a.model < 0 or a.model >= models_len:
                    raise ValueError("Agent model index out of range")

    def _convert_name_to_snake_case(self, name: str) -> str:
        """Convert name to snake case."""
        return name.replace(" ", "_").lower()

    def build_agents(self) -> Graph:
        """Build agents from config."""
        try:
            builder = GraphBuilder()

            # 1. Load Models from config
            logger.info("Loading models from config...")
            models = [
                LiteLLMModel(
                    client_args={
                        "api_key": settings.litellm_master_key,
                        "api_base": settings.litellm_base_url,
                        "use_litellm_proxy": True,
                    },
                )
                for m in self.agent_config.models
            ]
            # 2. Load Agents from config
            logger.info("Loading agents from config...")
            for a in self.agent_config.agents:
                agent = Agent(
                    name=self._convert_name_to_snake_case(a.name),
                    model=models[a.model] if a.model is not None else None,
                    system_prompt=a.system_prompt,
                )
                builder.add_node(agent, self._convert_name_to_snake_case(a.name))

            # 3. Setting up subagents from config
            logger.info("Setting up subagents from config...")
            for h in self.agent_config.handoffs:
                builder.add_edge(
                    self._convert_name_to_snake_case(h.from_agent),
                    self._convert_name_to_snake_case(h.to_agent),
                )
            # 4. Setting up entry point from config
            logger.info("Setting up entry point from config...")
            builder.set_entry_point(
                self._convert_name_to_snake_case(self.agent_config.entry_point)
            )
            # 5. Setting up additional settings from config
            logger.info("Setting up additional settings from config...")
            builder.set_max_node_executions(self.agent_config.max_node_execution)
            builder.set_execution_timeout(self.agent_config.max_execution_timeout)
            builder.reset_on_revisit(self.agent_config.reset_on_revisit)

            # 6. Build the graph
            logger.info("Building the graph...")
            graph = builder.build()
            return graph
        except Exception as e:
            raise ValueError(f"Error building agents: {e}")
