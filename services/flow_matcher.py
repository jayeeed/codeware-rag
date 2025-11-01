import json
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class FlowMatcherService:
    """
    Service for matching user queries against predefined flow triggers.
    """

    def __init__(self, flow_config_path: str):
        """
        Initialize the FlowMatcherService.
        """
        self.flow_config_path = flow_config_path
        self.flows: List[Dict[str, Any]] = []
        self.load_flows()

    def load_flows(self) -> None:
        """
        Load flow definitions from the JSON configuration file.
        """
        try:
            config_path = Path(self.flow_config_path)

            if not config_path.exists():
                logger.error(
                    f"Flow configuration file not found: {self.flow_config_path}"
                )
                raise FileNotFoundError(
                    f"Flow configuration file not found: {self.flow_config_path}"
                )

            with open(config_path, "r", encoding="utf-8") as f:
                self.flows = json.load(f)

        except FileNotFoundError:
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in flow configuration file: {e}")
            raise json.JSONDecodeError(
                f"Invalid JSON in flow configuration file: {self.flow_config_path}",
                e.doc,
                e.pos,
            )
        except Exception as e:
            logger.error(f"Error loading flow configuration: {e}")
            raise

    def match_flow(self, query: str) -> Optional[str]:
        """
        Match a user query against flow keywords to find a matching trigger.
        """
        if not query or not query.strip():
            return None

        query_lower = query.lower().strip()

        for flow in self.flows:
            if not flow.get("isStartFlow", False):
                continue

            keywords = flow.get("keywords", [])
            if not keywords:
                continue

            for keyword in keywords:
                if not keyword:
                    continue

                keyword_lower = keyword.lower()

                if keyword_lower in query_lower:
                    trigger_id = flow.get("id")
                    logger.info(
                        f"Flow matched: query='{query}', keyword='{keyword}', "
                        f"trigger_id='{trigger_id}'"
                    )
                    return trigger_id

        logger.debug(f"No flow match found for query: '{query}'")
        return None
