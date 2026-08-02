import { FileCode2, Download, ExternalLink, Code2, Layout, FileText } from 'lucide-react';
import { Button } from './ui/button';
import { useChatStore, type ArtifactData } from '@/store/useChatStore';

export default function ArtifactCard({ artifact }: { artifact: ArtifactData }) {
  const { openArtifact } = useChatStore();

  const getIcon = () => {
    switch (artifact.type) {
      case 'html': return <Layout className="w-5 h-5 text-indigo-400" />;
      case 'css': return <FileCode2 className="w-5 h-5 text-blue-400" />;
      case 'code': return <Code2 className="w-5 h-5 text-yellow-400" />;
      case 'markdown': return <FileText className="w-5 h-5 text-emerald-400" />;
      default: return <FileCode2 className="w-5 h-5 text-slate-400" />;
    }
  };

  const handleDownload = () => {
    let extension = '.txt';
    let mimeType = 'text/plain';
    
    if (artifact.type === 'html') { extension = '.html'; mimeType = 'text/html'; }
    else if (artifact.type === 'css') { extension = '.css'; mimeType = 'text/css'; }
    else if (artifact.type === 'markdown') { extension = '.md'; mimeType = 'text/markdown'; }
    
    const blob = new Blob([artifact.content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${artifact.title.replace(/\s+/g, '_').toLowerCase()}${extension}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleOpenNewTab = () => {
    const win = window.open('', '_blank');
    if (win) {
      if (artifact.type === 'html') {
        win.document.write(artifact.content);
      } else {
        win.document.write(`<pre style="word-wrap: break-word; white-space: pre-wrap;">${artifact.content.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</pre>`);
      }
      win.document.close();
    }
  };

  return (
    <div className="mt-4 border border-slate-700/60 bg-slate-800/40 rounded-xl overflow-hidden shadow-sm transition-all hover:border-slate-600/80 w-full max-w-sm">
      <div className="flex items-center p-4 gap-4">
        <div className="flex-shrink-0 w-10 h-10 bg-slate-800 rounded-lg flex items-center justify-center border border-slate-700/50">
          {getIcon()}
        </div>
        
        <div className="flex-1 min-w-0">
          <h4 className="text-sm font-semibold text-slate-200 truncate">{artifact.title}</h4>
          <p className="text-xs text-slate-400 capitalize">{artifact.type} Artifact</p>
        </div>
      </div>
      
      <div className="border-t border-slate-700/50 bg-slate-900/30 px-3 py-2 flex items-center justify-between">
        <Button 
          variant="ghost" 
          size="sm" 
          onClick={() => openArtifact(artifact)}
          className="text-xs text-blue-400 hover:text-blue-300 hover:bg-blue-500/10 px-3 py-1 h-7 rounded-md font-medium"
        >
          Preview &rarr;
        </Button>
        
        <div className="flex gap-1">
          <Button 
            variant="ghost" 
            size="icon" 
            onClick={handleOpenNewTab}
            title="Open in new tab"
            className="w-7 h-7 text-slate-400 hover:text-slate-200 hover:bg-slate-700"
          >
            <ExternalLink className="w-3.5 h-3.5" />
          </Button>
          <Button 
            variant="ghost" 
            size="icon" 
            onClick={handleDownload}
            title="Download"
            className="w-7 h-7 text-slate-400 hover:text-slate-200 hover:bg-slate-700"
          >
            <Download className="w-3.5 h-3.5" />
          </Button>
        </div>
      </div>
    </div>
  );
}
