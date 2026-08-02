import { ChevronDown, ChevronUp, FileText } from 'lucide-react';
import { useState } from 'react';

interface SourceCardProps {
  source: {
    document: string;
    page: string;
    episode?: string;
    chunk: string;
    quote: string;
  };
}

export default function SourceCard({ source }: SourceCardProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-slate-900 border border-slate-700 rounded-lg overflow-hidden mt-3 max-w-sm">
      <button 
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between p-3 text-left hover:bg-slate-800 transition-colors"
      >
        <div className="flex items-center space-x-2 overflow-hidden">
          <FileText className="w-4 h-4 text-blue-400 flex-shrink-0" />
          <span className="text-sm font-medium text-slate-200 truncate">{source.document}</span>
        </div>
        {expanded ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
      </button>
      
      {expanded && (
        <div className="p-3 pt-0 border-t border-slate-800 text-xs text-slate-400">
          <div className="flex flex-wrap gap-2 mb-2">
            <span className="bg-slate-800 px-2 py-1 rounded">Page: {source.page}</span>
            {source.episode && <span className="bg-slate-800 px-2 py-1 rounded">Ep: {source.episode}</span>}
            <span className="bg-slate-800 px-2 py-1 rounded">Chunk: {source.chunk}</span>
          </div>
          <div className="bg-slate-950 p-2 rounded border border-slate-800 mt-2 italic">
            "{source.quote}"
          </div>
        </div>
      )}
    </div>
  );
}
