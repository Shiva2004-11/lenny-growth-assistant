import { useEffect, useRef, useState, type UIEvent } from 'react';
import Sidebar from '@/components/Sidebar';
import ChatMessage from '@/components/ChatMessage';
import MessageInput from '@/components/MessageInput';
import { useChatStore, type Message } from '@/store/useChatStore';
import api from '@/services/api';
import toast from 'react-hot-toast';
import ArtifactViewer from '@/components/ArtifactViewer';
import { Bot, Download, FileText, CheckCircle, FileCode2, FileType2 } from 'lucide-react';

export default function Chat() {
  console.log("Rendering Chat");
  const { 
    setSessions, 
    currentSessionId, 
    setCurrentSessionId, 
    messages, 
    setMessages, 
    addMessage, 
    updateLastMessage,
    isGenerating,
    setIsGenerating,
    uploadedDocument,
    artifactOpen
  } = useChatStore();
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const [isScrolledUp, setIsScrolledUp] = useState(false);
  const [exportOpen, setExportOpen] = useState(false);

  const scrollToBottom = () => {
    if (!isScrolledUp) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isGenerating, isScrolledUp]);

  const handleScroll = (e: UIEvent<HTMLDivElement>) => {
    const { scrollTop, scrollHeight, clientHeight } = e.currentTarget;
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 50;
    setIsScrolledUp(!isAtBottom);
  };

  // Global Keyboard Shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey && e.key.toLowerCase() === 'n') {
        e.preventDefault();
        api.post('/sessions/', { title: 'New Chat' }).then(res => {
          const state = useChatStore.getState();
          state.setSessions([res.data, ...state.sessions]);
          state.setCurrentSessionId(res.data.id);
        }).catch(() => toast.error('Failed to create new chat'));
      }
      if (e.ctrlKey && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        document.getElementById('sidebar-search-input')?.focus();
      }
      if (e.key === '/' && document.activeElement?.tagName !== 'TEXTAREA' && document.activeElement?.tagName !== 'INPUT') {
        e.preventDefault();
        const textarea = document.querySelector('textarea');
        if (textarea) textarea.focus();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  // Load Sessions
  useEffect(() => {
    const fetchSessions = async () => {
      try {
        const response = await api.get('/sessions/');
        setSessions(response.data);
        if (response.data.length > 0 && !useChatStore.getState().currentSessionId) {
          setCurrentSessionId(response.data[0].id);
        }
      } catch (error) {
        toast.error('Failed to load chat history');
      }
    };
    fetchSessions();
  }, []);

  // Load Messages for Session
  useEffect(() => {
    const fetchMessages = async () => {
      if (!currentSessionId) return;
      try {
        const response = await api.get(`/messages/${currentSessionId}`);
        setMessages(response.data);
      } catch (error) {
        toast.error('Failed to load messages');
      }
    };
    fetchMessages();
  }, [currentSessionId]);

  const handleExport = (format: 'markdown' | 'html' | 'pdf') => {
    if (format === 'pdf') {
      window.print();
      setExportOpen(false);
      return;
    }
    
    const activeSession = useChatStore.getState().sessions.find(s => s.id === currentSessionId);
    const title = activeSession?.title || 'Chat_Export';
    
    if (format === 'markdown') {
      const mdContent = `# ${title}\n\n` + messages.map(m => `**${m.role === 'user' ? 'You' : 'Assistant'}**:\n${m.content}`).join('\n\n---\n\n');
      const blob = new Blob([mdContent], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${title}.md`;
      a.click();
    } else if (format === 'html') {
      const htmlContent = `<html><head><title>${title}</title><style>body{font-family:sans-serif;max-width:800px;margin:0 auto;padding:20px;line-height:1.6;} .message{margin-bottom:20px;padding:15px;border-radius:8px;} .user{background:#f1f5f9;color:#0f172a;} .assistant{background:#f8fafc;color:#334155;border:1px solid #e2e8f0;}</style></head><body><h1>${title}</h1>` + 
        messages.map(m => `<div class="message ${m.role}"><strong>${m.role === 'user' ? 'You' : 'Assistant'}</strong><br/>${m.content.replace(/\n/g, '<br/>')}</div>`).join('') + `</body></html>`;
      const blob = new Blob([htmlContent], { type: 'text/html' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${title}.html`;
      a.click();
    }
    setExportOpen(false);
  };

  const handleSendMessage = async (text: string) => {
    const activeSessionId = useChatStore.getState().currentSessionId;
    if (!activeSessionId) {
      toast.error('Please create or select a chat session first');
      return;
    }

    const isFirstMessage = useChatStore.getState().messages.length === 0;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
    };
    
    addMessage(userMessage);
    setIsGenerating(true);

    if (isFirstMessage) {
      api.post(`/sessions/${activeSessionId}/auto-title`).then((res) => {
        const state = useChatStore.getState();
        const updatedSessions = state.sessions.map(s => 
          s.id === activeSessionId ? { ...s, title: res.data.title } : s
        );
        state.setSessions(updatedSessions);
      }).catch(console.error);
    }

    const assistantMessage: Message = {
      id: (Date.now() + 1).toString(),
      role: 'assistant',
      content: '',
    };
    addMessage(assistantMessage);

    abortControllerRef.current = new AbortController();

    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch('http://localhost:8000/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          session_id: activeSessionId,
          message: text
        }),
        signal: abortControllerRef.current.signal
      });

      if (!response.ok) {
        throw new Error('Network response was not ok');
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (reader) {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          const chunk = decoder.decode(value, { stream: true });
          
          if (chunk.startsWith('data: ')) {
            const lines = chunk.split('\n');
            for (const line of lines) {
              if (line.startsWith('data: ')) {
                try {
                  const dataStr = line.slice(6);
                  if (dataStr === '[DONE]') continue;
                  const data = JSON.parse(dataStr);
                  
                  if (data.type === 'token') {
                    updateLastMessage(data.content);
                  } else if (data.type === 'sources') {
                    useChatStore.setState(state => {
                      const newMessages = [...state.messages];
                      newMessages[newMessages.length - 1].sources = data.sources;
                      return { messages: newMessages };
                    });
                  } else if (data.type === 'artifacts') {
                    useChatStore.setState(state => {
                      const newMessages = [...state.messages];
                      newMessages[newMessages.length - 1].artifacts = data.artifacts;
                      return { messages: newMessages };
                    });
                  }
                } catch (e) {
                }
              }
            }
          } else {
            updateLastMessage(chunk);
          }
        }
      }
    } catch (error: any) {
      if (error.name !== 'AbortError') {
        toast.error('Failed to send message');
        updateLastMessage('\n\n*Error: Failed to get response from server.*');
      }
    } finally {
      setIsGenerating(false);
      abortControllerRef.current = null;
    }
  };

  const handleStop = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      setIsGenerating(false);
    }
  };

  return (
    <div className="flex h-screen bg-[#0f172a] overflow-hidden text-slate-100 dark">
      <Sidebar />
      
      <div className="flex-1 flex flex-row relative h-full overflow-hidden">
        {/* Chat Area Container */}
        <main className={`flex flex-col relative h-full transition-all duration-300 ${
          artifactOpen ? 'hidden md:flex md:w-[55%]' : 'w-full flex'
        }`}>
          {/* Header Options */}
        <div className="absolute top-4 right-4 z-10 flex gap-2 no-print">
          <div className="relative">
            <button 
              onClick={() => setExportOpen(!exportOpen)}
              className="p-2 bg-slate-800/80 hover:bg-slate-700 rounded-lg text-slate-300 border border-slate-700/50 shadow-sm transition-colors flex items-center gap-2 text-sm font-medium"
            >
              <Download className="w-4 h-4" /> Export
            </button>
            {exportOpen && (
              <div className="absolute right-0 top-full mt-2 w-40 bg-slate-800 border border-slate-700 rounded-lg shadow-xl py-1 z-50">
                <button onClick={() => handleExport('markdown')} className="w-full text-left px-4 py-2 text-sm text-slate-300 hover:bg-slate-700 hover:text-white flex items-center gap-2"><FileType2 className="w-4 h-4"/> Markdown</button>
                <button onClick={() => handleExport('html')} className="w-full text-left px-4 py-2 text-sm text-slate-300 hover:bg-slate-700 hover:text-white flex items-center gap-2"><FileCode2 className="w-4 h-4"/> HTML</button>
                <button onClick={() => handleExport('pdf')} className="w-full text-left px-4 py-2 text-sm text-slate-300 hover:bg-slate-700 hover:text-white flex items-center gap-2"><FileText className="w-4 h-4"/> PDF (Print)</button>
              </div>
            )}
          </div>
        </div>

        {/* Chat Area */}
        <div 
          className="flex-1 overflow-y-auto px-4 md:px-8 pt-16 pb-32 print:p-0 print:pt-0"
          onScroll={handleScroll}
        >
          <div className="max-w-4xl mx-auto flex flex-col">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center pt-16">
                <div className="w-16 h-16 bg-blue-600/20 rounded-2xl flex items-center justify-center mb-6 shadow-lg shadow-blue-500/10">
                  <Bot className="w-8 h-8 text-blue-500" />
                </div>
                <h2 className="text-2xl font-bold mb-2">How can I help you today?</h2>
                <p className="text-slate-400 max-w-md mb-8">
                  I'm Lenny Growth Assistant. Ask me anything about growth, marketing, or select a document to analyze.
                </p>

                {uploadedDocument && (
                  <div className="w-full max-w-md p-4 bg-slate-800/50 border border-emerald-500/30 rounded-xl mb-8 flex flex-col items-center shadow-sm">
                    <div className="flex items-center gap-2 text-emerald-400 mb-2">
                      <CheckCircle className="w-5 h-5" />
                      <span className="font-semibold">Document Ready</span>
                    </div>
                    <span className="text-sm text-slate-300 font-medium truncate max-w-[250px]">{uploadedDocument.filename}</span>
                    <span className="text-xs text-slate-500 mt-1">Indexed completely</span>
                  </div>
                )}

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-xl">
                  {['Summarize this episode', 'Biggest product lessons', 'Startup advice', 'Write Ship30 essay'].map(prompt => (
                    <button
                      key={prompt}
                      onClick={() => handleSendMessage(prompt)}
                      className="p-3 text-sm text-left bg-slate-800/40 hover:bg-slate-800 border border-slate-700/50 rounded-xl text-slate-300 hover:text-white transition-all shadow-sm"
                    >
                      "{prompt}"
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg, index) => (
                <ChatMessage 
                  key={msg.id || index} 
                  message={msg} 
                  isGenerating={isGenerating && index === messages.length - 1} 
                />
              ))
            )}
            
            {/* Loading Indicator */}
            {isGenerating && messages.length > 0 && messages[messages.length - 1].content === '' && (
              <div className="flex w-full justify-start mb-6">
                <div className="flex items-center gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-teal-600 flex items-center justify-center">
                    <Bot className="w-5 h-5 text-white" />
                  </div>
                  <div className="px-5 py-4 rounded-2xl glass-card rounded-tl-sm shadow-lg flex items-center space-x-1">
                    <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                    <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                    <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce"></div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="absolute bottom-0 left-0 right-0 p-4 md:p-6 bg-gradient-to-t from-[#0f172a] via-[#0f172a]/95 to-transparent no-print">
          <MessageInput onSendMessage={handleSendMessage} onStop={handleStop} />
        </div>
        </main>

        {/* Artifact Viewer Container */}
        {artifactOpen && (
          <div className="w-full md:w-[45%] h-full flex-shrink-0 z-50">
            <ArtifactViewer />
          </div>
        )}
      </div>
    </div>
  );
}
