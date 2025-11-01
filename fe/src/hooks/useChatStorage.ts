import { useState, useEffect } from "react";

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  flowTriggered?: boolean;
}

const STORAGE_KEY = "chatea_messages";

export const useChatStorage = () => {
  const [messages, setMessages] = useState<Message[]>([]);

  // Load messages from localStorage on mount
  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored);
        setMessages(parsed);
      }
    } catch (error) {
      console.error("Error loading messages from localStorage:", error);
    }
  }, []);

  // Save messages to localStorage whenever they change
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
    } catch (error) {
      console.error("Error saving messages to localStorage:", error);
    }
  }, [messages]);

  const addMessage = (role: "user" | "assistant", content: string, flowTriggered?: boolean) => {
    const newMessage: Message = {
      id: `${Date.now()}-${Math.random()}`,
      role,
      content,
      timestamp: Date.now(),
      flowTriggered,
    };
    setMessages((prev) => [...prev, newMessage]);
  };

  const updateLastMessage = (content: string, flowTriggered?: boolean) => {
    setMessages((prev) => {
      if (prev.length === 0) return prev;
      const updated = [...prev];
      updated[updated.length - 1] = {
        ...updated[updated.length - 1],
        content,
        ...(flowTriggered !== undefined && { flowTriggered }),
      };
      return updated;
    });
  };

  const clearMessages = () => {
    setMessages([]);
    localStorage.clear();
  };

  return {
    messages,
    addMessage,
    updateLastMessage,
    clearMessages,
  };
};
