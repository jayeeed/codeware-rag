from fastapi import APIRouter
from .chat import chat_handler
from .chatbot import chatbot_flow_trigger_handler
from models.schemas import (
    ChatRequest,
    ChatResponse,
    ChatbotFlowRequest,
    ChatbotFlowResponse,
)

api_router = APIRouter()


@api_router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main chat endpoint that handles user queries.
    """
    request_dict = request.model_dump()
    return await chat_handler(request_dict)


@api_router.post("/chatbot", response_model=ChatbotFlowResponse)
async def chatbot_flow_trigger_endpoint(request: ChatbotFlowRequest):
    """
    External chatbot flow trigger endpoint.
    """
    request_dict = request.model_dump()
    return await chatbot_flow_trigger_handler(request_dict)
