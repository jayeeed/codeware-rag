import { Button } from "@/components/ui/button";
import { RotateCcw } from "lucide-react";

interface ChatHeaderProps {
  onReset: () => void;
}

export const ChatHeader = ({ onReset }: ChatHeaderProps) => {
  return (
    <header className="fixed top-0 left-0 right-0 z-10 bg-background/80 backdrop-blur-sm border-b border-border">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <h1 className="text-4xl font-bold tracking-tight">
          <span className="text-[hsl(190,70%,60%)]">C</span>
          <span className="text-[hsl(75,65%,55%)]">h</span>
          <span className="text-[hsl(50,85%,60%)]">a</span>
          <span className="text-[hsl(165,60%,70%)]">t</span>
          <span className="text-[hsl(75,55%,65%)]">e</span>
          <span className="text-[hsl(310,60%,70%)]">a</span>
        </h1>
        <Button
          variant="outline"
          size="icon"
          onClick={onReset}
          className="rounded-full hover:bg-destructive hover:text-destructive-foreground transition-colors"
          title="Clear all chats"
        >
          <RotateCcw className="h-4 w-4" />
        </Button>
      </div>
    </header>
  );
};
