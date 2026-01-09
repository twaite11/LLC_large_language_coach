"use client";

import React, { useState, useEffect, useRef } from 'react';
import { Terminal, Send, Shield, Zap, LayoutDashboard, Database, User, Activity, Lock, LogOut, UserPlus } from 'lucide-react';

// --- CONFIGURATION ---
const DEMO_MODE = false; 

export default function CEODashboard() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [token, setToken] = useState(null);
  
  if (!isAuthenticated) {
    return <LoginScreen onLogin={(t) => { setToken(t); setIsAuthenticated(true); }} />;
  }

  return (
    <div className="flex h-screen bg-[#0a0a0a] text-gray-100 font-sans selection:bg-amber-500/30">
      <Sidebar />
      <MainInterface token={token} />
    </div>
  );
}

// --- SUB-COMPONENTS ---

function LoginScreen({ onLogin }) {
  const [isRegistering, setIsRegistering] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccessMsg('');

    if (DEMO_MODE) {
      setTimeout(() => onLogin('demo_user'), 800);
      return;
    }

    try {
      const formData = new FormData();
      formData.append('username', username);
      formData.append('password', password);

      const endpoint = isRegistering ? 'http://localhost:8000/register' : 'http://localhost:8000/token';
      
      // Add timeout to prevent hanging
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
      
      const res = await fetch(endpoint, {
        method: 'POST',
        body: formData,
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      // Check if response is ok before parsing JSON
      let data;
      try {
        data = await res.json();
      } catch (jsonErr) {
        throw new Error('Invalid response from server');
      }

      if (!res.ok) {
        throw new Error(data.detail || data.message || 'Authentication failed');
      }
      
      if (isRegistering) {
        setSuccessMsg("Account created! Please log in.");
        setIsRegistering(false);
        setPassword(''); // Clear password for security
        setUsername(''); // Clear username too
      } else {
        onLogin(data.access_token);
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        setError('Request timed out. Please check if the backend server is running.');
      } else if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
        setError('Cannot connect to server. Make sure the backend is running on http://localhost:8000');
      } else {
        setError(err.message || 'An error occurred during registration');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-screen w-full bg-[#050505] flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="mb-8 text-center">
          <div className="h-16 w-16 bg-gradient-to-tr from-amber-600 to-yellow-400 rounded-full mx-auto flex items-center justify-center mb-4 shadow-[0_0_30px_rgba(245,158,11,0.2)]">
            <Shield className="h-8 w-8 text-black" />
          </div>
          <h1 className="text-3xl font-light tracking-tight text-white mb-2">CEO Alignment Engine</h1>
          <p className="text-gray-500 text-sm tracking-widest uppercase">
            {isRegistering ? 'New User Registration' : 'Secure Access Portal'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 backdrop-blur-md bg-white/5 p-8 rounded-2xl border border-white/10 shadow-2xl relative overflow-hidden">
          {loading && <div className="absolute inset-0 bg-black/50 z-10 flex items-center justify-center"><Activity className="animate-spin text-amber-500"/></div>}
          
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-1 uppercase tracking-wider">Identity</label>
            <input 
              type="text" 
              value={username}
              onChange={e => setUsername(e.target.value)}
              required
              className="w-full bg-black/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-amber-500 transition-colors"
              placeholder="Username"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-1 uppercase tracking-wider">Secure Key</label>
            <input 
              type="password" 
              value={password}
              onChange={e => setPassword(e.target.value)}
              required
              className="w-full bg-black/50 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-amber-500 transition-colors"
              placeholder="••••••••"
            />
          </div>
          
          {error && <div className="p-3 bg-red-900/20 border border-red-900/50 rounded-lg text-red-200 text-xs">{error}</div>}
          {successMsg && <div className="p-3 bg-green-900/20 border border-green-900/50 rounded-lg text-green-200 text-xs">{successMsg}</div>}

          <button 
            type="submit"
            disabled={loading}
            className="w-full bg-amber-600 hover:bg-amber-500 text-black font-semibold py-3 rounded-lg transition-all transform active:scale-95 flex items-center justify-center gap-2"
          >
            {isRegistering ? <UserPlus className="h-4 w-4" /> : <Lock className="h-4 w-4" />}
            {isRegistering ? 'Create Account' : 'Authenticate'}
          </button>

          <div className="pt-4 border-t border-white/5 text-center">
            <button 
              type="button"
              onClick={() => { setIsRegistering(!isRegistering); setError(''); setSuccessMsg(''); }}
              className="text-xs text-gray-500 hover:text-amber-500 transition-colors"
            >
              {isRegistering ? "Already have access? Login" : "Need access? Register Protocol"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function Sidebar() {
  return (
    <div className="w-20 lg:w-64 border-r border-white/5 bg-[#080808] flex flex-col justify-between hidden md:flex">
      <div className="p-6">
        <div className="flex items-center gap-3 text-amber-500 mb-10">
          <Terminal className="h-6 w-6" />
          <span className="font-bold tracking-tight hidden lg:block">NEXUS</span>
        </div>
        
        <nav className="space-y-2">
          <NavItem icon={<LayoutDashboard />} label="Command Center" active />
          <NavItem icon={<Database />} label="Knowledge Base" />
          <NavItem icon={<Activity />} label="Performance" />
        </nav>
      </div>

      <div className="p-6 border-t border-white/5">
        <div className="flex items-center gap-3 text-gray-500 hover:text-white cursor-pointer transition-colors">
          <User className="h-5 w-5" />
          <span className="text-sm font-medium hidden lg:block">Profile</span>
        </div>
      </div>
    </div>
  );
}

function NavItem({ icon, label, active }) {
  return (
    <div className={`flex items-center gap-3 px-4 py-3 rounded-xl cursor-pointer transition-all ${active ? 'bg-white/10 text-white' : 'text-gray-500 hover:text-gray-300 hover:bg-white/5'}`}>
      {React.cloneElement(icon, { size: 20 })}
      <span className="text-sm font-medium hidden lg:block">{label}</span>
    </div>
  );
}

function MainInterface({ token }) {
  const [messages, setMessages] = useState([
    { role: 'ai', content: "Systems online. Multi-Agent Board initialized (Health, Executive, Relationship). How can we serve your strategic vision?" }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [alignmentOpen, setAlignmentOpen] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const newMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, newMsg]);
    setInput('');
    setLoading(true);

    try {
      if (DEMO_MODE) {
        await new Promise(r => setTimeout(r, 1500));
        setMessages(prev => [...prev, { role: 'ai', content: "Demo Mode: Backend unavailable." }]);
        return;
      }

      // Real Backend Call
      const res = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ message: newMsg.content })
      });
      
      const data = await res.json();
      
      if (!res.ok) {
        if (res.status === 401) {
          window.location.reload(); // Force logout on token expiry
          return;
        }
        throw new Error(data.detail || "Error connecting to Neural Core");
      }

      setMessages(prev => [...prev, { role: 'ai', content: data.response }]);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'ai', content: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col relative overflow-hidden">
      {/* Header */}
      <header className="h-16 border-b border-white/5 flex items-center justify-between px-8 bg-[#0a0a0a]/50 backdrop-blur-sm z-10">
        <div className="flex items-center gap-4">
          <div className={`h-2 w-2 rounded-full ${loading ? 'bg-amber-500 animate-pulse' : 'bg-emerald-500'}`}></div>
          <span className="text-xs font-mono text-gray-400 uppercase tracking-widest">
            {loading ? 'CONSULTING EXPERTS...' : 'BOARD ONLINE'}
          </span>
        </div>
        <button 
          onClick={() => setAlignmentOpen(true)}
          className="bg-white/5 hover:bg-white/10 border border-white/10 text-amber-500 text-xs font-bold py-2 px-4 rounded-full flex items-center gap-2 transition-all hover:scale-105"
        >
          <Zap className="h-3 w-3" />
          GENERATE DAILY ALIGNMENT
        </button>
      </header>

      {/* Chat Area */}
      <div className="flex-1 overflow-y-auto p-6 md:p-10 space-y-8 scrollbar-hide">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-3xl ${msg.role === 'user' ? 'bg-amber-600/10 border border-amber-600/20' : 'bg-white/5 border border-white/5'} rounded-2xl p-6 relative group`}>
              <div className="absolute -top-3 left-6 text-[10px] font-mono text-gray-500 bg-[#0a0a0a] px-2 uppercase tracking-widest border border-white/10 rounded-full">
                {msg.role === 'user' ? 'CEO' : 'CHIEF OF STAFF'}
              </div>
              <p className="text-sm md:text-base leading-relaxed text-gray-200 whitespace-pre-wrap">{msg.content}</p>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-white/5 rounded-2xl p-6 flex items-center gap-2">
              <span className="text-xs font-mono text-gray-500 animate-pulse">Syncing with Health, Exec, and Relationship Agents...</span>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-6 md:p-10 bg-gradient-to-t from-[#0a0a0a] to-transparent">
        <form onSubmit={sendMessage} className="max-w-4xl mx-auto relative">
          <input 
            type="text" 
            value={input}
            onChange={e => setInput(e.target.value)}
            placeholder="Direct the board..."
            className="w-full bg-[#111] border border-white/10 rounded-2xl pl-6 pr-14 py-4 text-white placeholder-gray-600 focus:outline-none focus:border-amber-500/50 focus:ring-1 focus:ring-amber-500/50 transition-all shadow-2xl"
          />
          <button 
            type="submit"
            disabled={!input.trim()}
            className="absolute right-3 top-3 bg-amber-600 hover:bg-amber-500 text-black p-2 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="h-5 w-5" />
          </button>
        </form>
      </div>

      {/* Alignment Modal Overlay */}
      {alignmentOpen && (
        <AlignmentModal token={token} onClose={() => setAlignmentOpen(false)} />
      )}
    </div>
  );
}

function AlignmentModal({ token, onClose }) {
  const [report, setReport] = useState(null);

  useEffect(() => {
      fetch('http://localhost:8000/daily-alignment', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      })
      .then(res => res.json())
      .then(data => setReport(data.alignment_plan))
      .catch(err => setReport("Failed to generate alignment. Ensure backend is running."));
  }, [token]);

  return (
    <div className="absolute inset-0 z-50 bg-black/80 backdrop-blur-md flex items-center justify-center p-4">
      <div className="bg-[#111] border border-white/10 w-full max-w-2xl rounded-3xl overflow-hidden shadow-2xl animate-in fade-in zoom-in duration-300">
        <div className="bg-amber-600/10 border-b border-amber-600/20 p-6 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <Zap className="h-5 w-5 text-amber-500" />
            <h2 className="text-xl font-light text-white tracking-tight">Daily Alignment Protocol</h2>
          </div>
          <button onClick={onClose} className="text-gray-500 hover:text-white"><LogOut size={20}/></button>
        </div>
        
        <div className="p-8 min-h-[300px] max-h-[60vh] overflow-y-auto">
          {!report ? (
            <div className="flex flex-col items-center justify-center h-full space-y-4">
              <Activity className="h-10 w-10 text-amber-500 animate-spin" />
              <p className="text-gray-500 font-mono text-sm">ANALYZING 24H VECTOR HISTORY...</p>
            </div>
          ) : (
            <div className="prose prose-invert prose-p:text-gray-300 prose-headings:text-amber-500">
              <pre className="whitespace-pre-wrap font-sans text-sm leading-7">{report}</pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}