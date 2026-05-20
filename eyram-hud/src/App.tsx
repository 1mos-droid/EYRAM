import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const SWARM_AGENTS = [
  { id: "EYRAM", role: "Swarm Manager", status: "ONLINE", color: "cyan" },
  { id: "RED", role: "Offensive Security", status: "STANDBY", color: "red" },
  { id: "PROXY", role: "Comms & PR", status: "STANDBY", color: "purple" },
  { id: "ARCHITECT", role: "Lead Developer", status: "STANDBY", color: "emerald" },
];

export default function EyramDashboard() {
  const [activeTab, setActiveTab] = useState("CORE");
  const [targetedAgent, setTargetedAgent] = useState("EYRAM");
  
  const [status, setStatus] = useState("AWAITING DIRECTIVE");
  const [currentTask, setCurrentTask] = useState("Idling. Ready for command input.");
  const [subtitles, setSubtitles] = useState({ speaker: "", text: "" });
  const [terminalLogs, setTerminalLogs] = useState<string[]>([]);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [inputText, setInputText] = useState("");
  
  // Project Trends Data
  const [projects] = useState([
    { name: "Groq Auto-Responder", progress: 25, status: "ARCHITECTING", color: "bg-cyan-500" },
    { name: "Supabase Migration", progress: 90, status: "FINALIZING", color: "bg-emerald-500" },
    { name: "Org CMS (Firebase)", progress: 100, status: "DEPLOYED", color: "bg-slate-600" },
  ]);

  const wsRef = useRef<WebSocket | null>(null);
  const logsEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const ws = new WebSocket('ws://127.0.0.1:8000/eyram-stream');
    wsRef.current = ws;

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'STATUS') setStatus(data.payload);
      if (data.type === 'THOUGHT') setCurrentTask(data.payload); // Catches the ReAct loop thought
      if (data.type === 'SUBTITLE') { setSubtitles({ speaker: data.payload.speaker, text: data.payload.text }); setIsSpeaking(true); }
      if (data.type === 'IDLE') setIsSpeaking(false);
      if (data.type === 'LOG') setTerminalLogs(prev => [...prev.slice(-49), data.payload]);
    };

    return () => ws.close();
  }, []);

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [terminalLogs]);

  const handleCommandSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || !wsRef.current) return;
    const payload = targetedAgent === "EYRAM" ? inputText : `@${targetedAgent} ${inputText}`;
    wsRef.current.send(JSON.stringify({ type: 'TEXT_COMMAND', payload }));
    setInputText("");
    setActiveTab("CORE");
  };

  return (
    <div className="w-screen h-screen flex bg-slate-950 font-mono text-cyan-400 selection:bg-cyan-900">
      
      {/* LEFT SIDEBAR: SYSTEM LOGS */}
      <div className="w-1/4 max-w-sm border-r border-slate-800 bg-slate-900/50 flex flex-col">
        <div className="p-4 border-b border-slate-800 bg-slate-900">
          <h2 className="text-[10px] font-bold tracking-widest text-cyan-600 uppercase">Swarm Router // Terminal</h2>
        </div>
        <div className="flex-1 overflow-y-auto p-4 space-y-2 text-[10px] font-sans">
          {terminalLogs.map((log, i) => (
            <div key={i} className="leading-relaxed text-slate-400 border-l border-slate-700 pl-2">
              {log}
            </div>
          ))}
          <div ref={logsEndRef} />
        </div>
      </div>

      {/* MAIN STAGE */}
      <div className="flex-1 flex flex-col relative overflow-hidden">
        
        {/* TOP NAVIGATION BAR */}
        <div className="w-full p-4 flex justify-between items-center border-b border-slate-800/50">
          <div className="flex gap-6 pl-4 text-sm tracking-widest font-bold">
            <button onClick={() => setActiveTab("CORE")} className={`transition-colors ${activeTab === "CORE" ? "text-cyan-400 border-b-2 border-cyan-400 pb-1" : "text-slate-600 hover:text-slate-400"}`}>
              COMMAND_CENTER
            </button>
            <button onClick={() => setActiveTab("SWARM")} className={`transition-colors ${activeTab === "SWARM" ? "text-cyan-400 border-b-2 border-cyan-400 pb-1" : "text-slate-600 hover:text-slate-400"}`}>
              SWARM_ROSTER
            </button>
          </div>
          <span className="text-[10px] tracking-[0.3em] font-bold uppercase text-slate-500 bg-slate-900 px-3 py-1 rounded-full border border-slate-800">
            SYS: <span className="text-cyan-400">{status}</span>
          </span>
        </div>

        {/* DYNAMIC VIEW AREA */}
        <div className="flex-1 overflow-y-auto p-6">
          <AnimatePresence mode="wait">
            
            {/* VIEW 1: COMMAND CENTER (Redesigned) */}
            {activeTab === "CORE" && (
              <motion.div key="core" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="h-full flex flex-col justify-between">
                
                {/* HUD Grid */}
                <div className="grid grid-cols-3 gap-6 flex-1">
                  
                  {/* Left Column: Task & Trends */}
                  <div className="flex flex-col gap-6">
                    {/* Active Task Panel */}
                    <div className="bg-slate-900/40 border border-slate-800 rounded-lg p-4">
                      <h3 className="text-[9px] tracking-widest text-slate-500 mb-3 border-b border-slate-800 pb-2">ACTIVE DIRECTIVE</h3>
                      <p className="text-sm text-cyan-300 font-sans leading-relaxed">
                        {currentTask}
                      </p>
                    </div>

                    {/* Project Trends Panel */}
                    <div className="bg-slate-900/40 border border-slate-800 rounded-lg p-4 flex-1">
                      <h3 className="text-[9px] tracking-widest text-slate-500 mb-4 border-b border-slate-800 pb-2">PROJECT TRENDS</h3>
                      <div className="space-y-4">
                        {projects.map((proj, i) => (
                          <div key={i}>
                            <div className="flex justify-between text-[10px] mb-1">
                              <span className="text-slate-300">{proj.name}</span>
                              <span className="text-slate-500">{proj.status}</span>
                            </div>
                            <div className="w-full bg-slate-800 rounded-full h-1">
                              <div className={`${proj.color} h-1 rounded-full`} style={{ width: `${proj.progress}%` }}></div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Center Column: Optic Core */}
                  <div className="flex flex-col items-center justify-center">
                    <motion.div
                      animate={{
                        scale: isSpeaking ? [1, 1.1, 1] : [1, 1.02, 1],
                        boxShadow: isSpeaking ? "0px 0px 60px 10px rgba(6,182,212,0.15)" : "0px 0px 20px 2px rgba(6,182,212,0.05)"
                      }}
                      transition={{ repeat: Infinity, duration: isSpeaking ? 0.4 : 3, ease: "easeInOut" }}
                      className="w-48 h-48 rounded-full border border-slate-700 bg-slate-900 flex items-center justify-center relative"
                    >
                      <div className="w-40 h-40 rounded-full border border-slate-800 flex items-center justify-center">
                         <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 20, ease: "linear" }} className="w-32 h-32 rounded-full border-t border-b border-cyan-500/50 opacity-50" />
                      </div>
                      <motion.div animate={{ opacity: isSpeaking ? [0.4, 0.8, 0.4] : 0.2 }} transition={{ repeat: Infinity, duration: isSpeaking ? 0.4 : 2 }} className="absolute w-16 h-16 bg-cyan-400 rounded-full blur-2xl" />
                    </motion.div>
                  </div>

                  {/* Right Column: Active Agents Mini-View */}
                  <div className="flex flex-col gap-3">
                    <h3 className="text-[9px] tracking-widest text-slate-500 mb-1 border-b border-slate-800 pb-2">SWARM TELEMETRY</h3>
                    {SWARM_AGENTS.map((agent) => (
                      <div key={agent.id} className="bg-slate-900/40 border border-slate-800 rounded-lg p-3 flex justify-between items-center">
                        <div>
                          <h4 className={`text-xs font-bold text-${agent.color}-400`}>{agent.id}</h4>
                          <span className="text-[9px] text-slate-500 font-sans">{agent.role}</span>
                        </div>
                        <span className={`w-2 h-2 rounded-full ${agent.status === 'ONLINE' ? 'bg-cyan-400 animate-pulse' : 'bg-slate-700'}`}></span>
                      </div>
                    ))}
                  </div>

                </div>

                {/* Subtitles Area (Anchored to bottom of view) */}
                <div className="h-24 flex items-end justify-center pb-2">
                  {subtitles.text && (
                    <motion.div key={subtitles.speaker + subtitles.text} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="flex flex-col items-center text-center max-w-2xl bg-slate-900/80 px-6 py-3 rounded-xl border border-slate-700 shadow-xl">
                      <span className="text-[9px] font-bold tracking-[0.2em] text-cyan-500 mb-1 uppercase">{subtitles.speaker}</span>
                      <p className="text-lg font-medium text-slate-200 leading-snug">{subtitles.text}</p>
                    </motion.div>
                  )}
                </div>
              </motion.div>
            )}

            {/* VIEW 2: THE SWARM ROSTER (Unchanged) */}
            {activeTab === "SWARM" && (
              <motion.div key="swarm" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="h-full">
                <div className="grid grid-cols-2 gap-6 max-w-4xl mx-auto">
                  {SWARM_AGENTS.map((agent) => (
                    <div 
                      key={agent.id} 
                      onClick={() => setTargetedAgent(agent.id)}
                      className={`cursor-pointer border p-6 rounded-xl transition-all duration-300 ${targetedAgent === agent.id ? `border-${agent.color}-500 bg-slate-800/80 shadow-[0_0_20px_rgba(0,0,0,0.5)]` : 'border-slate-800 bg-slate-900/40 hover:border-slate-600'}`}
                    >
                      <div className="flex justify-between items-start mb-4">
                        <h3 className={`text-xl font-bold tracking-widest text-${agent.color}-400`}>{agent.id}</h3>
                        <span className={`text-[9px] px-2 py-1 rounded border tracking-widest ${agent.status === 'ONLINE' ? 'bg-cyan-900/30 border-cyan-800 text-cyan-400' : 'bg-slate-800 border-slate-700 text-slate-400'}`}>
                          {agent.status}
                        </span>
                      </div>
                      <p className="text-sm text-slate-500 font-sans mb-6">{agent.role}</p>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}

          </AnimatePresence>
        </div>

        {/* INPUT COMMAND BAR */}
        <div className="p-6 bg-slate-900 border-t border-slate-800 z-10">
          <form onSubmit={handleCommandSubmit} className="max-w-4xl mx-auto flex gap-4 relative">
            <div className={`absolute left-4 top-1/2 transform -translate-y-1/2 flex items-center gap-2 ${targetedAgent === "EYRAM" ? "text-cyan-600" : "text-white"}`}>
              {targetedAgent !== "EYRAM" && <span className="text-[10px] bg-slate-800 px-2 py-1 rounded font-bold tracking-wider">@{targetedAgent}</span>}
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m9 18 6-6-6-6"/></svg>
            </div>
            <input 
              type="text" 
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={targetedAgent === "EYRAM" ? "Enter general directive..." : `Send direct orders to ${targetedAgent}...`}
              className={`w-full bg-slate-950 border text-slate-200 py-4 rounded-lg focus:outline-none transition-all font-sans text-base shadow-inner ${targetedAgent === "EYRAM" ? "border-slate-700 pl-12 pr-6 focus:border-cyan-500" : "border-slate-600 pl-24 pr-6 focus:border-slate-400"}`}
            />
          </form>
        </div>

      </div>
    </div>
  );
}
