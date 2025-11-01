import { useEffect, useRef, useState } from "react";
import { ChatBubble } from "@/components/ChatBubble";
import { ChatHeader } from "@/components/ChatHeader";
import { ChatInput } from "@/components/ChatInput";
import { useChatStorage } from "@/hooks/useChatStorage";
import { toast } from "sonner";
import { v4 as uuidv4 } from 'uuid';

const WEBHOOK_URL = "http://127.0.0.1:8000/chat";
const USER_ID_KEY = "chatea_user_id";

// Get or create user_id
const getUserId = (): string => {
  let userId = localStorage.getItem(USER_ID_KEY);
  if (!userId) {
    userId = uuidv4();
    localStorage.setItem(USER_ID_KEY, userId);
  }
  return userId;
};

const Index = () => {
  const { messages, addMessage, updateLastMessage, clearMessages } = useChatStorage();
  const [isLoading, setIsLoading] = useState(false);
  const chatContainerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSendMessage = async (message: string) => {
    // Add user message
    addMessage("user", message);
    setIsLoading(true);

    try {
      const userId = getUserId();
      
      const response = await fetch(WEBHOOK_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ 
          question: message,
          user_id: userId 
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // Handle streaming response
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error("Response body is not readable");
      }

      // Initialize assistant message
      addMessage("assistant", "");
      let accumulatedResponse = "";

      while (true) {
        const { done, value } = await reader.read();
        
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        accumulatedResponse += chunk;
      }

      // Parse the JSON response and extract answer
      try {
        const responseData = JSON.parse(accumulatedResponse);
        const answer = responseData.answer || "";
        const flowTriggered = responseData.flow_triggered;
        
        updateLastMessage(answer, flowTriggered);
      } catch (parseError) {
        console.error("Error parsing response:", parseError);
        updateLastMessage(accumulatedResponse || "I received your message but couldn't generate a response.");
      }

    } catch (error) {
      console.error("Error sending message:", error);
      toast.error("Failed to send message. Please check if the webhook is running.");
      
      // Add error message
      addMessage(
        "assistant",
        "Sorry, I couldn't connect to the server. Please make sure the webhook at http://127.0.0.1:8000/chat is running."
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    clearMessages();
    toast.success("Chat history cleared!");
  };

  return (
    <div className="h-screen flex flex-col bg-background">
      <ChatHeader onReset={handleReset} />
      
      {/* Chat messages area */}
      <div className="flex-1 overflow-y-auto pt-20 pb-28" ref={chatContainerRef}>
        <div className="container mx-auto px-4 max-w-3xl">
          <div className="bg-chat-window rounded-3xl p-6 min-h-[calc(100vh-14rem)] border-2 border-foreground/10">
            {messages.length === 0 ? (
              <div className="flex items-center justify-center h-full text-muted-foreground">
                <p className="text-center">
                  Start a conversation by typing a message below!
                </p>
              </div>
            ) : (
              <div className="space-y-2">
                {messages.map((msg) => (
                  <ChatBubble 
                    key={msg.id} 
                    message={msg.content} 
                    role={msg.role} 
                    flowTriggered={msg.flowTriggered}
                  />
                ))}
                {isLoading && (
                  <div className="flex justify-start">
                    <div className="bg-assistant-message text-assistant-message-foreground px-5 py-3 rounded-3xl rounded-bl-md animate-pulse">
                      <p className="text-sm">Typing...</p>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      <ChatInput onSendMessage={handleSendMessage} disabled={isLoading} />
      
      {/* Copyright notice - positioned in bottom left corner */}
      <div className="fixed bottom-6 left-12 text-sm text-muted-foreground z-50 bg-background/80 px-2 py-1 rounded">
        © {new Date().getFullYear()} jayed. All rights reserved.
      </div>
    </div>
  );
};

export default Index;
