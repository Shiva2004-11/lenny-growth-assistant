import { X, Copy, Download, ExternalLink, Check, Code2, Layout, FileText, FileCode2 } from 'lucide-react';
import { Button } from './ui/button';
import { useChatStore } from '@/store/useChatStore';
import MarkdownRenderer from './MarkdownRenderer';
import { useState } from 'react';
import toast from 'react-hot-toast';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

export default function ArtifactViewer() {
  const { activeArtifact, artifactOpen, closeArtifact } = useChatStore();
  const [copied, setCopied] = useState(false);

  if (!activeArtifact || !artifactOpen) {
    return null;
  }

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(activeArtifact.content);
      setCopied(true);
      toast.success('Copied to clipboard');
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      toast.error('Failed to copy code');
    }
  };

  const handleDownload = () => {
    let extension = '.txt';
    let mimeType = 'text/plain';
    
    if (activeArtifact.type === 'html') { extension = '.html'; mimeType = 'text/html'; }
    else if (activeArtifact.type === 'css') { extension = '.css'; mimeType = 'text/css'; }
    else if (activeArtifact.type === 'markdown') { extension = '.md'; mimeType = 'text/markdown'; }
    
    const blob = new Blob([activeArtifact.content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${activeArtifact.title.replace(/\s+/g, '_').toLowerCase()}${extension}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleOpenNewTab = () => {
    const win = window.open('', '_blank');
    if (win) {
      if (activeArtifact.type === 'html') {
        win.document.write(activeArtifact.content);
      } else {
        win.document.write(`<pre style="word-wrap: break-word; white-space: pre-wrap;">${activeArtifact.content.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</pre>`);
      }
      win.document.close();
    }
  };

  const getIcon = () => {
    switch (activeArtifact.type) {
      case 'html': return <Layout className="w-4 h-4 text-indigo-400" />;
      case 'css': return <FileCode2 className="w-4 h-4 text-blue-400" />;
      case 'code': return <Code2 className="w-4 h-4 text-yellow-400" />;
      case 'markdown': return <FileText className="w-4 h-4 text-emerald-400" />;
      default: return <FileCode2 className="w-4 h-4 text-slate-400" />;
    }
  };

  return (
    <div className="flex flex-col h-full w-full bg-slate-900 border-l border-slate-700/50 shadow-2xl transition-all duration-300 ease-in-out absolute md:relative z-40 md:z-0 left-0 md:left-auto top-0 md:top-auto">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 bg-slate-800/80 border-b border-slate-700/50">
        <div className="flex items-center gap-3 overflow-hidden">
          <div className="flex-shrink-0 w-8 h-8 bg-slate-700/50 rounded-lg flex items-center justify-center">
            {getIcon()}
          </div>
          <div className="flex flex-col truncate">
            <h3 className="text-sm font-semibold text-slate-200 truncate">{activeArtifact.title}</h3>
            <span className="text-[10px] uppercase tracking-wider text-slate-400 font-medium">
              {activeArtifact.type}
            </span>
          </div>
        </div>
        
        <div className="flex items-center gap-1 flex-shrink-0">
          <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-slate-200" onClick={handleCopy} title="Copy code">
            {copied ? <Check className="w-4 h-4 text-green-500" /> : <Copy className="w-4 h-4" />}
          </Button>
          <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-slate-200" onClick={handleDownload} title="Download">
            <Download className="w-4 h-4" />
          </Button>
          <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-slate-200" onClick={handleOpenNewTab} title="Open in new tab">
            <ExternalLink className="w-4 h-4" />
          </Button>
          <div className="w-px h-4 bg-slate-700 mx-1"></div>
          <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-slate-200 hover:bg-red-500/10 hover:text-red-400 transition-colors" onClick={closeArtifact} title="Close viewer">
            <X className="w-5 h-5" />
          </Button>
        </div>
      </div>

      {/* Content Area */}
      <div className="flex-1 overflow-auto bg-slate-950 relative">
        {activeArtifact.type === 'html' ? (
          <iframe 
            srcDoc={activeArtifact.content} 
            className="w-full h-full border-none bg-white"
            title="HTML Preview"
            sandbox="allow-scripts allow-same-origin"
          />
        ) : activeArtifact.type === 'markdown' ? (
          <div className="p-6 md:p-8 max-w-3xl mx-auto">
            <MarkdownRenderer content={activeArtifact.content} />
          </div>
        ) : (
          <div className="w-full h-full p-4 overflow-auto bg-[#1e1e1e]">
            <SyntaxHighlighter
              language={activeArtifact.type === 'css' ? 'css' : 'javascript'}
              style={vscDarkPlus as any}
              customStyle={{ margin: 0, padding: 0, background: 'transparent' }}
              showLineNumbers={true}
            >
              {activeArtifact.content}
            </SyntaxHighlighter>
          </div>
        )}
      </div>
    </div>
  );
}
