from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.

    Attributes:
        user_id: Unique identifier for the user
        question: User's question in English, Bangla, or Banglish
    """

    user_id: str = Field(..., description="Unique identifier for the user")
    question: str = Field(..., description="User's question text")

    @field_validator("user_id")
    @classmethod
    def validate_user_id(cls, v: str) -> str:
        """Validate that user_id is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("user_id cannot be empty")
        return v.strip()

    @field_validator("question")
    @classmethod
    def validate_question(cls, v: str) -> str:
        """Validate that question is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("question cannot be empty")
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "user123",
                    "question": "What is the loan application process?",
                }
            ]
        }
    }


class ChatResponse(BaseModel):
    """
    Response model for chat endpoint.

    Attributes:
        answer: Generated answer or flow response
        sources: List of source document references (empty for flow responses)
        flow_triggered: Boolean indicating if a flow was triggered
    """

    answer: str = Field(..., description="Generated answer or flow response")
    sources: List[str] = Field(
        default_factory=list, description="List of source document references"
    )
    flow_triggered: bool = Field(
        default=False, description="Indicates if a predefined flow was triggered"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "answer": "Based on the documents, the loan application process involves...",
                    "sources": ["document1.pdf", "document2.pdf"],
                    "flow_triggered": False,
                },
                {
                    "answer": "Flow triggered for loan application service",
                    "sources": [],
                    "flow_triggered": True,
                },
            ]
        }
    }


class ChatbotFlowRequest(BaseModel):
    """
    Request model for chatbot flow trigger endpoint.

    Attributes:
        user_id: Optional unique identifier for the user
        trigger_id: Flow trigger identifier to execute
    """

    user_id: Optional[str] = Field(
        default="", description="Optional unique identifier for the user"
    )
    trigger_id: str = Field(..., description="Flow trigger identifier")

    @field_validator("trigger_id")
    @classmethod
    def validate_trigger_id(cls, v: str) -> str:
        """Validate that trigger_id is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("trigger_id cannot be empty")
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "user123",
                    "trigger_id": "loan_application_flow",
                }
            ]
        }
    }


class ChatbotFlowResponse(BaseModel):
    """
    Response model for chatbot flow trigger endpoint.

    Attributes:
        message: Flow message text
        options: List of option buttons for user interaction
        carousel: List of carousel items
        end: Boolean indicating if this is the end of the flow
        trigger_id: The triggered flow identifier
    """

    message: str = Field(..., description="Flow message text")
    options: List[Dict[str, Any]] = Field(
        default_factory=list, description="List of option buttons"
    )
    carousel: List[Dict[str, Any]] = Field(
        default_factory=list, description="List of carousel items"
    )
    end: bool = Field(default=False, description="Indicates if flow has ended")
    trigger_id: str = Field(..., description="The triggered flow identifier")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "Welcome to loan application service",
                    "options": [
                        {"label": "Apply for loan", "value": "apply_loan"},
                        {"label": "Check status", "value": "check_status"},
                    ],
                    "carousel": [],
                    "end": False,
                    "trigger_id": "loan_application_flow",
                }
            ]
        }
    }
