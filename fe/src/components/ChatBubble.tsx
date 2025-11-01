import { cn } from "@/lib/utils";

interface ChatBubbleProps {
  message: string;
  role: "user" | "assistant";
  flowTriggered?: boolean;
}

export const ChatBubble = ({ message, role, flowTriggered }: ChatBubbleProps) => {
  return (
    <div
      className={cn(
        "flex w-full mb-4 animate-in fade-in slide-in-from-bottom-2 duration-300",
        role === "user" ? "justify-end" : "justify-start"
      )}
    >
      <div
        className={cn(
          "max-w-[75%] px-5 py-3 rounded-3xl relative",
          "shadow-sm border-2 border-foreground/10",
          role === "user"
            ? "bg-user-message text-user-message-foreground rounded-br-md"
            : flowTriggered === false
            ? "bg-green-300 text-green-900 rounded-bl-md"
            : "bg-assistant-message text-assistant-message-foreground rounded-bl-md"
        )}
        style={{
          borderTopLeftRadius: role === "assistant" ? "1.5rem" : "1.5rem",
          borderTopRightRadius: role === "user" ? "1.5rem" : "1.5rem",
        }}
      >
        <p className="text-sm leading-relaxed whitespace-pre-wrap break-words">
          {message}
        </p>
      </div>
    </div>
  );
};
