import logging
import json
from pathlib import Path
from fastapi import HTTPException, status
from config import settings

logger = logging.getLogger(__name__)


async def chatbot_flow_trigger_handler(request: dict):
    """
    External chatbot flow trigger endpoint.
    """
    try:
        user_id = request.get("user_id", "")
        trigger_id = request.get("trigger_id", "")

        if not trigger_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="trigger_id is required"
            )

        logger.info(
            f"Processing flow trigger: user_id='{user_id}', trigger_id='{trigger_id}'"
        )

        flow_path = Path(settings.flow_config_path)
        with open(flow_path, "r", encoding="utf-8") as f:
            flows = json.load(f)

        target_flow = None
        for flow in flows:
            if flow.get("id") == trigger_id:
                target_flow = flow
                break

        if not target_flow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Flow with trigger_id '{trigger_id}' not found",
            )

        response = {
            "message": target_flow.get("message", ""),
            "options": target_flow.get("options", []),
            "carousel": target_flow.get("carousel", []),
            "end": target_flow.get("end", False),
            "trigger_id": trigger_id,
        }

        logger.info(f"Flow triggered successfully: trigger_id='{trigger_id}'")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chatbot flow trigger error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
