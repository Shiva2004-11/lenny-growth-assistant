import { useState, useRef, useEffect } from 'react';
import { Send, StopCircle } from 'lucide-react';
import { Button } from './ui/button';
import { useChatStore } from '@/store/useChatStore';


export default function MessageInput({ onSendMessage, onStop }: { onSendMessage: (msg: string) => void, onStop: () => void }) {
  console.log("Rendering MessageInput");
  const [input, setInput] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const isGenerating = useChatStore((state) => state.isGenerating);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [input]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSend = () => {
    if (input.trim() && !isGenerating) {
      onSendMessage(input.trim());
      setInput('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  return (
    <div className="relative w-full max-w-4xl mx-auto">
      <div className="flex gap-2 mb-2 px-1">
        <button 
          onClick={() => setInput('/ship30 ' + input.replace(/^\/ship30\s*/, ''))}
          className="text-xs font-medium px-3 py-1.5 rounded-full bg-slate-800/80 text-slate-300 hover:bg-blue-600 hover:text-white transition-colors flex items-center gap-1.5 border border-slate-700/50 shadow-sm"
          type="button"
        >
          <span>✍️</span> Write in Ship30 style
        </button>
      </div>
      <div className="glass-card flex items-end gap-2 p-2 focus-within:ring-1 focus-within:ring-slate-700 transition-all shadow-xl rounded-2xl bg-slate-900/80">
        <textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Message Lenny Growth Assistant..."
          className="flex-1 max-h-[200px] min-h-[44px] bg-transparent resize-none border-0 focus:ring-0 text-slate-100 placeholder:text-slate-500 py-3 px-4 text-sm leading-relaxed"
          rows={1}
        />
        
        {isGenerating ? (
          <Button 
            variant="ghost" 
            size="icon"
            onClick={onStop}
            className="h-10 w-10 flex-shrink-0 mb-1 mr-1 text-slate-400 hover:text-white"
          >
            <StopCircle className="w-5 h-5" />
          </Button>
        ) : (
          <Button 
            variant="ghost" 
            size="icon"
            onClick={handleSend}
            disabled={!input.trim()}
            className={`h-10 w-10 flex-shrink-0 mb-1 mr-1 transition-colors ${
              input.trim() 
                ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-md shadow-blue-900/20' 
                : 'text-slate-600 bg-slate-800/50 cursor-not-allowed'
            }`}
          >
            <Send className="w-4 h-4" />
          </Button>
        )}
      </div>
      <div className="text-center text-xs text-slate-500 mt-3 pb-2 font-medium">
        Lenny Growth Assistant can make mistakes. Verify important information.
      </div>
    </div>
  );
}
