import { useState } from 'react';
import { type Message, useChatStore } from '@/store/useChatStore';
import MarkdownRenderer from './MarkdownRenderer';
import SourceCard from './SourceCard';
import ArtifactCard from './ArtifactCard';
import { extractArtifact } from '@/utils/artifactUtils';
import { User, Bot, Download, ExternalLink, Copy, Check, ThumbsUp, ThumbsDown } from 'lucide-react';
import { Button } from './ui/button';
import toast from 'react-hot-toast';

export default function ChatMessage({ message, isGenerating = false }: { message: Message, isGenerating?: boolean }) {
  console.log("Rendering ChatMessage", message.id);
  const isUser = message.role === 'user';
  const [copied, setCopied] = useState(false);
  const toggleFeedback = useChatStore(state => state.toggleFeedback);

  // Extract artifact if any (only for assistant messages)
  const extraction = !isUser ? extractArtifact(message.content) : { hasArtifact: false, artifact: null, textContent: message.content };
  const { hasArtifact, artifact, textContent } = extraction;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      toast.success('Copied to clipboard');
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      toast.error('Failed to copy text');
    }
  };

  const handleDownload = (content: string, filename: string) => {
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'} mb-6`}>
      <div className={`flex max-w-[85%] ${isUser ? 'flex-row-reverse' : 'flex-row'} items-start gap-4`}>
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center shadow-md ${isUser ? 'bg-blue-600' : 'bg-teal-600'}`}>
          {isUser ? <User className="w-5 h-5 text-white" /> : <Bot className="w-5 h-5 text-white" />}
        </div>

        {/* Message Bubble */}
        <div className={`flex flex-col ${isUser ? 'items-end' : 'items-start'} min-w-0`}>
          <div 
            className={`px-5 py-4 rounded-2xl ${
              isUser 
                ? 'bg-blue-600 text-white rounded-tr-sm shadow-md shadow-blue-900/20' 
                : 'glass-card text-slate-200 rounded-tl-sm w-full shadow-lg'
            }`}
          >
            {isUser ? (
              <p className="whitespace-pre-wrap leading-relaxed">{message.content}</p>
            ) : (
              <div className="relative w-full">
                {textContent && <MarkdownRenderer content={textContent} />}
                
                {hasArtifact && artifact && (
                  <ArtifactCard artifact={{ ...artifact, messageId: message.id }} />
                )}

                {isGenerating && (
                  <span className="inline-block w-2 h-4 ml-1 bg-slate-400 animate-pulse align-middle" />
                )}
              </div>
            )}
          </div>

          {/* Action Row */}
          {!isUser && message.content && (
            <div className="mt-2 flex items-center gap-1 opacity-80 hover:opacity-100 transition-opacity">
              <Button
                variant="ghost"
                size="sm"
                onClick={handleCopy}
                className="h-8 px-2 text-slate-400 hover:text-slate-200 hover:bg-slate-800/50 transition-colors"
              >
                {copied ? <Check className="w-4 h-4 mr-1.5 text-green-500" /> : <Copy className="w-4 h-4 mr-1.5" />}
                <span className="text-xs">{copied ? 'Copied!' : 'Copy'}</span>
              </Button>
              
              <div className="w-px h-4 bg-slate-700 mx-1"></div>
              
              <Button
                variant="ghost"
                size="icon"
                onClick={() => toggleFeedback(message.id, 'like')}
                className={`h-8 w-8 transition-colors ${message.feedback === 'like' ? 'text-green-500 bg-green-500/10' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'}`}
              >
                <ThumbsUp className="w-4 h-4" />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => toggleFeedback(message.id, 'dislike')}
                className={`h-8 w-8 transition-colors ${message.feedback === 'dislike' ? 'text-red-500 bg-red-500/10' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'}`}
              >
                <ThumbsDown className="w-4 h-4" />
              </Button>
            </div>
          )}

          {/* Artifacts */}
          {message.artifacts && (
            <div className="mt-3 flex gap-2">
              {message.artifacts.markdown && (
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="bg-slate-900 border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white"
                  onClick={() => handleDownload(message.artifacts!.markdown!, 'artifact.md')}
                >
                  <Download className="w-4 h-4 mr-2" />
                  Download Markdown
                </Button>
              )}
              {message.artifacts.html && (
                <Button 
                  variant="outline" 
                  size="sm"
                  className="bg-slate-900 border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white"
                  onClick={() => {
                    const win = window.open('', '_blank');
                    if (win) {
                      win.document.write(message.artifacts!.html!);
                      win.document.close();
                    }
                  }}
                >
                  <ExternalLink className="w-4 h-4 mr-2" />
                  Preview HTML
                </Button>
              )}
            </div>
          )}

          {/* Sources */}
          {message.sources && message.sources.length > 0 && (
            <div className="mt-2 w-full flex flex-col gap-2">
              <span className="text-xs font-semibold text-slate-400 mt-2 uppercase tracking-wider">Sources</span>
              <div className="flex flex-wrap gap-2">
                {message.sources.map((source, idx) => (
                  <SourceCard key={idx} source={source} />
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
