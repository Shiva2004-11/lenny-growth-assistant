import { useChatStore, type Session } from '@/store/useChatStore';
import { useAuthStore } from '@/store/useAuthStore';
import { Button } from './ui/button';
import { Plus, MessageSquare, LogOut, Settings as SettingsIcon, UploadCloud, ChevronLeft, ChevronRight, Search, MoreHorizontal, Edit2, Trash2, Pin, PinOff, Check, X } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import api from '@/services/api';
import toast from 'react-hot-toast';
import { useState, useRef, useEffect } from 'react';

const SidebarSessionItem = ({ 
  session, 
  isActive, 
  onSelect 
}: { 
  session: Session; 
  isActive: boolean; 
  onSelect: () => void;
}) => {
  console.log("Rendering SidebarSessionItem", session.id);
  const [isHovered, setIsHovered] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isRenaming, setIsRenaming] = useState(false);
  const [renameValue, setRenameValue] = useState(session.title || 'New Chat');
  const { updateSessionTitle, deleteSession, toggleSessionPin } = useChatStore();
  const menuRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setIsMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    if (isRenaming && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isRenaming]);

  const handleRename = async (e?: React.MouseEvent) => {
    e?.stopPropagation();
    if (renameValue.trim() && renameValue !== session.title) {
      try {
        await api.put(`/sessions/${session.id}`, { title: renameValue.trim() });
        updateSessionTitle(session.id, renameValue.trim());
      } catch (error) {
        toast.error('Failed to rename session');
      }
    }
    setIsRenaming(false);
    setIsMenuOpen(false);
  };

  const handleDelete = async (e: React.MouseEvent) => {
    e.stopPropagation();
    if (window.confirm('Are you sure you want to delete this conversation?')) {
      try {
        await api.delete(`/sessions/${session.id}`);
        deleteSession(session.id);
      } catch (error) {
        toast.error('Failed to delete session');
      }
    }
  };

  const handleTogglePin = async (e: React.MouseEvent) => {
    e.stopPropagation();
    const newPinState = !session.is_pinned;
    try {
      await api.patch(`/sessions/${session.id}/pin`, { is_pinned: newPinState });
      toggleSessionPin(session.id, newPinState);
    } catch (error) {
      toast.error('Failed to pin session');
    }
    setIsMenuOpen(false);
  };

  if (isRenaming) {
    return (
      <div className={`w-full text-left px-3 py-2 rounded-lg flex items-center gap-2 transition-colors ${isActive ? 'bg-slate-800' : 'bg-slate-800/50'}`}>
        <MessageSquare className="w-4 h-4 flex-shrink-0 text-slate-400" />
        <input
          ref={inputRef}
          type="text"
          value={renameValue}
          onChange={(e) => setRenameValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') handleRename();
            if (e.key === 'Escape') setIsRenaming(false);
          }}
          className="flex-1 bg-slate-900 text-white px-2 py-1 rounded border border-blue-500/50 focus:outline-none text-sm"
        />
        <button onClick={handleRename} className="text-green-400 hover:text-green-300"><Check className="w-4 h-4" /></button>
        <button onClick={(e) => { e.stopPropagation(); setIsRenaming(false); }} className="text-slate-400 hover:text-slate-300"><X className="w-4 h-4" /></button>
      </div>
    );
  }

  return (
    <div
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      className="relative"
    >
      <button
        onClick={onSelect}
        className={`w-full text-left px-3 py-3 rounded-lg flex items-center gap-3 transition-colors ${
          isActive
            ? 'bg-slate-800 text-white shadow-sm'
            : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-200'
        }`}
      >
        <MessageSquare className="w-4 h-4 flex-shrink-0" />
        <span className="truncate text-sm font-medium pr-6">{session.title || 'New Chat'}</span>
        {session.is_pinned && !isActive && !isHovered && (
          <Pin className="w-3 h-3 absolute right-3 text-slate-500" />
        )}
      </button>

      {(isHovered || isMenuOpen) && (
        <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center bg-slate-800 rounded-md shadow-sm border border-slate-700/50 p-0.5" ref={menuRef}>
          <button 
            onClick={(e) => { e.stopPropagation(); setIsMenuOpen(!isMenuOpen); }}
            className="p-1.5 text-slate-400 hover:text-white rounded hover:bg-slate-700"
          >
            <MoreHorizontal className="w-4 h-4" />
          </button>
          
          {isMenuOpen && (
            <div className="absolute right-0 top-full mt-1 w-36 bg-slate-800 border border-slate-700 rounded-md shadow-xl py-1 z-50">
              <button 
                onClick={(e) => { e.stopPropagation(); setIsRenaming(true); setIsMenuOpen(false); }}
                className="w-full text-left px-4 py-2 text-sm text-slate-300 hover:bg-slate-700 hover:text-white flex items-center gap-2"
              >
                <Edit2 className="w-3.5 h-3.5" /> Rename
              </button>
              <button 
                onClick={handleTogglePin}
                className="w-full text-left px-4 py-2 text-sm text-slate-300 hover:bg-slate-700 hover:text-white flex items-center gap-2"
              >
                {session.is_pinned ? <><PinOff className="w-3.5 h-3.5" /> Unpin</> : <><Pin className="w-3.5 h-3.5" /> Pin</>}
              </button>
              <button 
                onClick={handleDelete}
                className="w-full text-left px-4 py-2 text-sm text-red-400 hover:bg-slate-700 hover:text-red-300 flex items-center gap-2"
              >
                <Trash2 className="w-3.5 h-3.5" /> Delete
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default function Sidebar() {
  console.log("Rendering Sidebar");
  const { sessions, currentSessionId, setCurrentSessionId, setSessions, theme, setTheme } = useChatStore();
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const handleNewChat = async () => {
    try {
      const response = await api.post('/sessions/', { title: 'New Chat' });
      const newSession = response.data;
      const currentSessions = useChatStore.getState().sessions;
      setSessions([newSession, ...currentSessions]);
      setCurrentSessionId(newSession.id);
    } catch (error) {
      toast.error('Failed to create new chat');
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      useChatStore.getState().setUploadedDocument({ filename: file.name, indexed: true, chunks: 0 }); // Mock chunk count for now
      toast.success('Document uploaded successfully');
    } catch (error) {
      toast.error('Failed to upload document');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const filteredSessions = sessions.filter(s => 
    s.title?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const pinnedSessions = filteredSessions.filter(s => s.is_pinned);
  const unpinnedSessions = filteredSessions.filter(s => !s.is_pinned);

  if (collapsed) {
    return (
      <div className="w-16 h-full glass border-r border-slate-800 flex flex-col items-center py-4 transition-all duration-300 z-10 hidden md:flex">
        <Button variant="ghost" size="icon" onClick={() => setCollapsed(false)} className="mb-4 text-slate-300 hover:text-white">
          <ChevronRight className="w-5 h-5" />
        </Button>
        <Button variant="ghost" size="icon" onClick={handleNewChat} className="mb-4 bg-blue-600/20 text-blue-400 hover:bg-blue-600/40">
          <Plus className="w-5 h-5" />
        </Button>
      </div>
    );
  }

  return (
    <div className="w-72 h-full glass border-r border-slate-800 flex flex-col transition-all duration-300 z-10 absolute md:relative flex-shrink-0">
      <div className="p-4 flex items-center justify-between border-b border-slate-800/50">
        <h1 className="font-bold text-lg text-slate-100 truncate">Lenny Growth</h1>
        <Button variant="ghost" size="icon" onClick={() => setCollapsed(true)} className="text-slate-400 hover:text-white hidden md:flex">
          <ChevronLeft className="w-5 h-5" />
        </Button>
      </div>

      <div className="p-4 space-y-3">
        <Button onClick={handleNewChat} className="w-full justify-start bg-blue-600 hover:bg-blue-700 text-white shadow-md shadow-blue-900/20">
          <Plus className="w-4 h-4 mr-2" />
          New Chat <span className="ml-auto text-xs opacity-50 font-normal hidden sm:inline">Ctrl+N</span>
        </Button>
        
        <div className="relative">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input 
            type="text" 
            placeholder="Search chats... (Ctrl+K)" 
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-900/80 border border-slate-700 rounded-lg pl-9 pr-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-blue-500/50 transition-colors placeholder:text-slate-600"
            id="sidebar-search-input"
          />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-3 space-y-1 custom-scrollbar pb-2">
        {pinnedSessions.length > 0 && (
          <div className="mb-4">
            <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 px-1">Pinned</div>
            <div className="space-y-1">
              {pinnedSessions.map((session) => (
                <SidebarSessionItem 
                  key={session.id} 
                  session={session} 
                  isActive={currentSessionId === session.id} 
                  onSelect={() => setCurrentSessionId(session.id)} 
                />
              ))}
            </div>
          </div>
        )}
        
        {unpinnedSessions.length > 0 && (
          <div>
            {pinnedSessions.length > 0 && <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 px-1">Recent</div>}
            <div className="space-y-1">
              {unpinnedSessions.map((session) => (
                <SidebarSessionItem 
                  key={session.id} 
                  session={session} 
                  isActive={currentSessionId === session.id} 
                  onSelect={() => setCurrentSessionId(session.id)} 
                />
              ))}
            </div>
          </div>
        )}

        {filteredSessions.length === 0 && (
          <div className="text-center text-slate-500 text-sm mt-10">
            No chats found
          </div>
        )}
      </div>

      <div className="p-4 border-t border-slate-800/50 space-y-2">
        <div>
          <input
            type="file"
            id="file-upload"
            className="hidden"
            onChange={handleFileUpload}
            disabled={uploading}
          />
          <label htmlFor="file-upload">
            <div className={`w-full flex items-center justify-start px-4 py-2 rounded-md text-sm font-medium transition-colors cursor-pointer border border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}>
              <UploadCloud className="w-4 h-4 mr-2" />
              {uploading ? 'Uploading...' : 'Upload Document'}
            </div>
          </label>
        </div>

        <div className="flex items-center justify-between pt-2">
          <Button variant="ghost" className="justify-start text-slate-400 hover:text-white px-2 w-full truncate" onClick={() => navigate('/settings')}>
            <SettingsIcon className="w-4 h-4 mr-2 flex-shrink-0" />
            <span className="truncate">{user?.username || 'Settings'}</span>
          </Button>
          
          <Button 
            variant="ghost" 
            size="icon" 
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="text-slate-400 hover:text-blue-400 flex-shrink-0 ml-1"
            title="Toggle Theme"
          >
            {theme === 'dark' ? <span className="text-lg">☀️</span> : <span className="text-lg">🌙</span>}
          </Button>

          <Button variant="ghost" size="icon" onClick={handleLogout} className="text-slate-400 hover:text-red-400 flex-shrink-0 ml-1">
            <LogOut className="w-4 h-4" />
          </Button>
        </div>
      </div>
    </div>
  );
}
