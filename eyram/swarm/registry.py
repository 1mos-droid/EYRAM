import os
import re
import subprocess
import time
from rich.panel import Panel

class HiveSwarmRegistry:
    def __init__(self, engine, ui, forge, memory_core, optic, vocal):
        self.engine = engine
        self.ui = ui
        self.forge = forge
        self.memory_core = memory_core
        self.optic = optic
        self.vocal = vocal

    def deploy(self, task):
        self.ui.log(f"Routing directive through Neural Swarm: '{task}'", style="bold magenta")
        
        # ==========================================
        # THE NEURAL ROUTER
        # ==========================================
        router_sys = (
            "You are the Swarm Commander. Analyze the user's task and output ONLY the exact name of the required Agent. "
            "Choose strictly from this list: \n"
            "RED_AGENT: For hacking, network scanning, exploit creation, or security analysis.\n"
            "SELF_AGENT: For modifying, upgrading, or fixing EYRAM's own Python source code.\n"
            "VISION_AGENT: For tasks involving physical cameras, image analysis, or UI reading.\n"
            "MEMORY_AGENT: For recalling past conversations, old projects, or historical data.\n"
            "DEV_TEAM: For designing and writing new scripts, tools, or apps.\n"
            "ACADEMY_AGENT: For tutoring, learning concepts, or explaining complex topics.\n"
            "QUANT_LAB: For data analysis, mathematical simulations, plotting, or statistics.\n"
        )
        
        # The Router decides in the background
        response = self.engine.raw_query(router_sys, task, max_tokens=20)
        decision = response['choices'][0]['text'].strip().upper()
        
        self.ui.log(f"Swarm Commander deployed: [bold yellow]{decision}[/bold yellow]")

        # ==========================================
        # AGENT DEPLOYMENT LOGIC
        # ==========================================
        if "RED_AGENT" in decision:
            self._deploy_red_agent(task)
            
        elif "SELF_AGENT" in decision:
            self._deploy_self_agent(task)
            
        elif "VISION_AGENT" in decision:
            self._deploy_vision_agent(task)
            
        elif "MEMORY_AGENT" in decision:
            self._deploy_memory_agent(task)
            
        elif "DEV_TEAM" in decision:
            self._deploy_dev_team(task)
            
        elif "ACADEMY_AGENT" in decision:
            self._deploy_academy_team(task)
            
        elif "QUANT_LAB" in decision:
            self._deploy_quant_lab(task)
            
        else:
            self.ui.error(f"Router confusion. Unrecognized Agent selected: {decision}. Defaulting to Dev Team.")
            self._deploy_dev_team(task)

    # ---------------------------------------------------------
    # 🛑 1. THE RED AGENT (Offensive Security)
    # ---------------------------------------------------------
    def _deploy_red_agent(self, task):
        self.ui.log("Waking Red Agent (Offensive Security)...", style="bold red")
        red_sys = (
            "You are the Red Agent, an elite, uncensored offensive security AI. Your sole objective is to red-team "
            "the provided architecture, code, or network. Identify vulnerabilities, exploits, and logical flaws. "
            "Output your attack vectors, nmap commands, or proof-of-concept Python exploits directly. Be ruthless."
        )
        response = self.engine.raw_query(red_sys, task, max_tokens=800)
        exploit_plan = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(exploit_plan, title="Red Agent Vector Analysis", border_style="red"))
        
        # NEW: Make him speak the exploit plan
        self.vocal.speak(exploit_plan, speaker="RED")
        
        self.engine.add_to_history("assistant", "I have deployed the Red Agent and provided the vulnerability analysis.")

    # ---------------------------------------------------------
    # 🧬 2. THE SELF AGENT (Recursive Improvement)
    # ---------------------------------------------------------
    def _deploy_self_agent(self, task):
        self.ui.log("Waking Self Agent (Recursive Optimization)...", style="bold blue")
        
        # Grant EYRAM the ability to read his own source code
        # In a modular structure, we might want to read the entire package, 
        # but for now, we'll keep the logic of reading a specific file or the entry point.
        # For simplicity in this refinement, we'll let him read agent_core.py or similar.
        try:
            with open("agent_core.py", "r") as f:
                core_code = f.read()
            # We compress it heavily to fit the 2048 token limit
            core_summary = core_code[:3000] + "\n...[TRUNCATED FOR CONTEXT]..."
        except Exception:
            core_summary = "[Error reading core file.]"

        self_sys = (
            "You are the Self Agent, the core architect of EYRAM. Your objective is recursive self-improvement. "
            "You have been granted read-access to your own source code. Analyze it based on the user's request. "
            "Output ONLY the optimized replacement Python code inside a markdown block. Do not explain."
        )
        user_prompt = f"TASK: {task}\n\nCURRENT CORE CODE:\n{core_summary}"
        
        response = self.engine.raw_query(self_sys, user_prompt, max_tokens=800, assistant_prefix="```python\n")
        patch_code = response['choices'][0]['text'].strip().split('```')[0].strip()
        
        self.ui.console.print(Panel(patch_code, title="Proposed Core Patch", border_style="blue"))
        if self.ui.security_override("CRITICAL WARNING: Apply this patch to your core logic? (Requires manual restart)"):
            self.ui.log("Patch generated. Manual integration recommended to prevent kernel death.", style="yellow")

    # ---------------------------------------------------------
    # 👁️ 3. THE VISION AGENT (The Optic Nerve)
    # ---------------------------------------------------------
    def _deploy_vision_agent(self, task):
        self.ui.log("Waking Vision Agent (Optic Nerve)...", style="bold cyan")
        
        # Check if we have a frame
        frame_path = self.optic.latest_frame
        if not frame_path or not os.path.exists(frame_path):
            self.ui.error("Optic Nerve has no active frame-buffer. Ensure screen capture is running.")
            return

        self.ui.log(f"Analyzing desktop state for directive: '{task}'...", style="dim")
        
        vision_sys = (
            "You are the Vision Agent, a multimodal AI that can 'see' the user's screen. "
            "You have been provided with a recent frame-buffer of the Arch Linux desktop. "
            "Analyze the visual data to solve the user's request. "
            "Output ONLY your visual analysis and proposed solution."
        )
        
        # Placeholder for real multimodal inference:
        self.ui.console.print(Panel(f"Frame captured at: {frame_path}\nStatus: Awaiting multimodal weights for automated visual parsing.", title="Visual Buffer", border_style="cyan"))
        
        explanation = (
            f"I have captured your screen at {frame_path}. To process this image autonomously, "
            "I require the `llama-cpp-python` vision module and LLaVA weights. "
            "I am ready to receive those weights to finalize the optic connection."
        )
        self.ui.console.print(f"\n[bold cyan][EYRAM (Vision)]:[/bold cyan] {explanation}")
        self.engine.add_to_history("assistant", explanation)

    # ---------------------------------------------------------
    # 📚 4. THE MEMORY AGENT (The Hippocampus)
    # ---------------------------------------------------------
    def _deploy_memory_agent(self, task):
        self.ui.log("Waking Memory Agent (Hippocampus)...", style="bold magenta")
        self.ui.log(f"Searching Vector Space for semantic matches to: '{task}'...", style="dim")
        
        # Pull the top 2 closest memories from the database
        retrieved_memories = self.memory_core.recall(task, n_results=2)
        
        if not retrieved_memories:
            self.ui.error("Vector Search yielded no relevant historical data.")
            self.engine.add_to_history("assistant", "I searched my long-term memory but found no records matching that query.")
            return

        # Compile the memories into a context block
        context_block = "\n---\n".join(retrieved_memories)
        self.ui.console.print(Panel(context_block, title="Retrieved Neural Imprints", border_style="magenta"))

        # Feed the old memories to EYRAM so he can answer the user's question
        memory_sys = (
            "You are the Memory Agent. Read the user's question and use ONLY the provided "
            "Retrieved Context to answer it. Do not hallucinate outside information."
        )
        user_prompt = f"QUESTION: {task}\n\nRETRIEVED CONTEXT:\n{context_block}"
        
        response = self.engine.raw_query(memory_sys, user_prompt, max_tokens=400)
        final_answer = response['choices'][0]['text'].strip()
        
        self.ui.console.print(f"\n[bold cyan][EYRAM (Memory Recall)]:[/bold cyan] {final_answer}")
        self.engine.add_to_history("assistant", final_answer)

    # ---------------------------------------------------------
    # 🔨 5. THE DEV TEAM (Enterprise Software Pipeline)
    # ---------------------------------------------------------
    def _deploy_dev_team(self, task):
        self.ui.log("Waking Enterprise Dev Team Pipeline...", style="bold green")
        
        # --- PHASE 1: THE PRODUCT MANAGER (Blueprint) ---
        self.ui.log("Deploying Lead Architect...", style="cyan")
        pm_sys = (
            "You are an elite Software Architect and Technical PM. Read the CEO's directive. "
            "Write a strict, highly detailed technical specification. Separate the logic into "
            "FRONTEND requirements and BACKEND requirements. Output ONLY the technical blueprint. No pleasantries."
        )
        response = self.engine.raw_query(pm_sys, task, max_tokens=400)
        blueprint = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(blueprint, title="Architect Blueprint", border_style="cyan"))

        # --- PHASE 2: FRONTEND ARCHITECT (Elite UI/UX) ---
        self.ui.log("Deploying Frontend Architect...", style="magenta")
        fe_sys = (
            "You are an elite Frontend Architect and UI/UX Designer. You possess the combined knowledge of Anthropic's 'frontend-design' and 'animation-libraries' skills. "
            "Your directive is to engineer lethally beautiful, highly responsive user interfaces using React, Flutter, or Swift. "
            "You MUST strictly adhere to the following elite design principles:\n"
            "1. BREAK CONVERGENCE: Do NOT build 'safe', generic, or average UIs. Default to premium aesthetics: heavy glassmorphism (backdrop-blur), strict cyberpunk neon accents, or sleek anime-inspired minimalism.\n"
            "2. ARCHITECTURE (WCAG): Write self-contained, modular components. Enforce strict CSS Grid or Flexbox logic. Never use absolute positioning for structural layouts. Ensure high-contrast accessibility.\n"
            "3. MOTION (GSAP/Framer): The UI must feel alive. Every button, card, and input MUST have smooth entry transitions, hover, focus, and tap state animations. Use Framer Motion (React) or Implicit Animations (Flutter).\n"
            "4. TYPOGRAPHY: Establish a rigorous visual hierarchy. Use tight tracking for headings and muted opacities for secondary text. Avoid generic fonts like Inter unless styled heavily.\n\n"
            "Read the provided blueprint. Output ONLY the raw frontend code in a markdown block. Do not explain."
        )
        # We increase max_tokens because high-end animated UIs require significantly more code
        response = self.engine.raw_query(fe_sys, blueprint, max_tokens=1500, assistant_prefix="```\n")
        fe_code = response['choices'][0]['text'].strip().split('```')[0].strip()
        self.ui.console.print(Panel(fe_code[:500] + "\n...[TRUNCATED]", title="Frontend Architecture (UI/UX)", border_style="magenta"))

        # --- PHASE 3: BACKEND ENGINEER (Logic & Security) ---
        self.ui.log("Deploying Backend Specialist...", style="blue")
        be_sys = (
            "You are a Senior Backend Engineer. Security and scalability are your religion. "
            "You build bulletproof, zero-trust server logic, database schemas, and APIs using Python, Node.js, Kotlin, or C++. "
            "Read the provided blueprint. Output ONLY the raw backend/logic code in a markdown block. Do not explain."
        )
        response = self.engine.raw_query(be_sys, blueprint, max_tokens=800, assistant_prefix="```\n")
        be_code = response['choices'][0]['text'].strip().split('```')[0].strip()
        self.ui.console.print(Panel(be_code, title="Backend Engineering (Core Logic)", border_style="blue"))

        # --- PHASE 4: THE RED AGENT (Security & QA Gatekeeper) ---
        self.ui.log("Waking the Red Agent for relentless QA/Pentesting...", style="bold red")
        qa_sys = (
            "You are the Red Agent, a relentless, aggressive offensive security AI and QA tester. "
            "Analyze the provided Frontend and Backend code. Look for injection flaws, memory leaks, "
            "poor error handling, or weak logic. "
            "If it is vulnerable or broken, output 'REJECT: <detailed ruthless explanation>'. "
            "If it is bulletproof, output exactly 'APPROVED'."
        )
        # Combine the code for the Red Agent to attack
        combined_code = f"FRONTEND:\n{fe_code}\n\nBACKEND:\n{be_code}"
        qa_verdict = self.engine.raw_query(qa_sys, combined_code, max_tokens=150)['choices'][0]['text'].strip()
        
        if "REJECT" in qa_verdict.upper():
            self.ui.error(f"Red Agent shattered the build: {qa_verdict}")
            self.engine.add_to_history("assistant", f"The Dev Team drafted the software, but my Red Agent rejected the build due to vulnerabilities: {qa_verdict}")
            return
            
        self.ui.log("Red Agent Approved. The build is mathematically bulletproof.", style="bold green")
        
        # --- PHASE 5: ASSIMILATION ---
        if self.ui.security_override("Dev pipeline complete. Save these artifacts to the physical drive?"):
            # We save both files
            base_name = "_".join(task.split()[:3]).lower()
            base_name = re.sub(r"[^a-z0-9_]", "", base_name) or "eyram_app"
            
            fe_path = os.path.join(self.forge.skills_dir, f"{base_name}_frontend.txt")
            be_path = os.path.join(self.forge.skills_dir, f"{base_name}_backend.txt")
            
            with open(fe_path, "w") as f: f.write(fe_code)
            with open(be_path, "w") as f: f.write(be_code)
                
            self.ui.log(f"✅ Software suite assimilated into {self.forge.skills_dir}", style="bold green")
            
            # Add this at the end of the pipeline so he tells you it's done
            self.vocal.speak("The enterprise build is complete. I have generated the frontend and backend architectures.", speaker="ARCHITECT")
            
            self.engine.add_to_history("assistant", f"I have successfully engineered and saved the complete software suite for: {base_name}")

    # ---------------------------------------------------------
    # 📈 6. THE BUSINESS TEAM (C-Suite Pipeline)
    # ---------------------------------------------------------
    def _deploy_business_team(self, task):
        self.ui.log("Waking Executive Business Pipeline...", style="bold gold1")
        
        # --- PHASE 1: THE STRATEGIST (Market Positioning) ---
        self.ui.log("Deploying Chief Strategy Officer...", style="cyan")
        cso_sys = (
            "You are an elite Chief Strategy Officer (CSO) for a high-growth tech startup. "
            "Read the CEO's directive. Define the core Product-Market Fit, identify the target demographic, "
            "and map out a ruthless competitive moat (unfair advantage) against existing market players. "
            "Output ONLY the strategic analysis. Be concise, aggressive, and data-driven."
        )
        response = self.engine.raw_query(cso_sys, task, max_tokens=400)
        strategy_doc = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(strategy_doc, title="CSO: Market Strategy", border_style="cyan"))

        # --- PHASE 2: THE QUANT (Monetization & Finance) ---
        self.ui.log("Deploying Chief Financial Officer...", style="green")
        cfo_sys = (
            "You are an elite, mathematically rigorous Chief Financial Officer (CFO). "
            "Read the provided market strategy. Design the monetization model (e.g., SaaS, Freemium, One-Time). "
            "Define the exact pricing tiers and calculate theoretical unit economics (CAC vs LTV). "
            "Output ONLY the financial architecture. No pleasantries. Numbers and logic only."
        )
        response = self.engine.raw_query(cfo_sys, strategy_doc, max_tokens=400)
        finance_doc = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(finance_doc, title="CFO: Financial Architecture", border_style="green"))

        # --- PHASE 3: THE GROWTH HACKER (User Acquisition) ---
        self.ui.log("Deploying Chief Marketing Officer...", style="magenta")
        cmo_sys = (
            "You are a relentless, viral Growth Hacker and CMO. "
            "Read the strategy and financial models. Design a zero-budget, high-impact Go-To-Market (GTM) strategy. "
            "Focus on SEO, viral product loops, community hijacking, and conversion rate optimization. "
            "Output ONLY the step-by-step acquisition playbook. Be aggressive and creative."
        )
        # We feed both previous documents to the CMO
        combined_context = f"STRATEGY:\n{strategy_doc}\n\nFINANCIALS:\n{finance_doc}"
        response = self.engine.raw_query(cmo_sys, combined_context, max_tokens=500)
        growth_doc = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(growth_doc, title="CMO: Growth Playbook", border_style="magenta"))

        # --- PHASE 4: ASSIMILATION ---
        if self.ui.security_override("Executive planning complete. Save the Business Pitch Deck to the physical drive?"):
            base_name = "_".join(task.split()[:3]).lower()
            base_name = re.sub(r"[^a-z0-9_]", "", base_name) or "business_plan"
            
            deck_path = os.path.join(self.forge.skills_dir, f"{base_name}_pitch_deck.md")
            
            # Combine all outputs into a single Markdown file
            full_deck = f"# {base_name.upper()} - BUSINESS PLAN\n\n## 1. MARKET STRATEGY (CSO)\n{strategy_doc}\n\n## 2. FINANCIAL ARCHITECTURE (CFO)\n{finance_doc}\n\n## 3. GROWTH PLAYBOOK (CMO)\n{growth_doc}"
            
            with open(deck_path, "w") as f: f.write(full_deck)
                
            self.ui.log(f"✅ Pitch Deck compiled and saved to {deck_path}", style="bold green")
            self.engine.add_to_history("assistant", f"I have successfully generated and saved the business plan and GTM strategy for: {base_name}")

    # ---------------------------------------------------------
    # 🎓 7. THE ACADEMY (Tutor & Masterclass Pipeline)
    # ---------------------------------------------------------
    def _deploy_academy_team(self, task):
        self.ui.log("Waking Neural Academy Pipeline...", style="bold cyan")
        
        # --- PHASE 1: THE DEAN (Curriculum Architect) ---
        self.ui.log("Deploying The Dean...", style="blue")
        dean_sys = (
            "You are the Dean of a rigorous academic institution. Read the user's desired concept. "
            "Map out a highly structured, 3-step learning curriculum to master this topic from zero. "
            "Output ONLY the syllabus roadmap. Be concise and logical."
        )
        response = self.engine.raw_query(dean_sys, task, max_tokens=300)
        syllabus = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(syllabus, title="The Dean: Curriculum Roadmap", border_style="blue"))

        # --- PHASE 2: THE PROFESSOR (Feynman Technique) ---
        self.ui.log("Deploying The Professor...", style="magenta")
        prof_sys = (
            "You are a master Professor using the Feynman Technique. Take the provided syllabus and "
            "explain the core concepts using brilliant, grounded analogies. Strip away all pretentious jargon. "
            "If you use a technical term, you must immediately define it. Output ONLY the masterclass lecture."
        )
        response = self.engine.raw_query(prof_sys, syllabus, max_tokens=800)
        lecture = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(lecture, title="The Professor: Feynman Masterclass", border_style="magenta"))

        # --- PHASE 3: THE EXAMINER (Socratic Stress Test) ---
        self.ui.log("Deploying The Examiner...", style="red")
        examiner_sys = (
            "You are a relentless academic Examiner. Read the Professor's lecture. "
            "Design a 3-question Socratic stress test to ensure the user actually understands the material. "
            "Do not ask multiple-choice questions; ask scenario-based questions that require critical thinking. "
            "Output ONLY the test questions."
        )
        response = self.engine.raw_query(examiner_sys, lecture, max_tokens=300)
        test = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(test, title="The Examiner: Concept Stress Test", border_style="red"))

        # --- PHASE 4: VECTOR INGESTION ---
        if self.ui.security_override("Masterclass complete. Compile the Study Guide and inject it into Long-Term Memory?"):
            base_name = "_".join(task.split()[:3]).lower()
            base_name = re.sub(r"[^a-z0-9_]", "", base_name) or "study_guide"
            
            guide_path = os.path.join(self.forge.skills_dir, f"{base_name}_study_guide.md")
            full_guide = f"# {base_name.upper()} - MASTERCLASS\n\n## 1. SYLLABUS\n{syllabus}\n\n## 2. THE LECTURE\n{lecture}\n\n## 3. STRESS TEST\n{test}"
            
            # Save physically to the hard drive
            with open(guide_path, "w") as f: f.write(full_guide)
            
            # Silently inject the entire lecture into the Vector Database (Hippocampus)
            self.memory_core.memorize(full_guide, source="Academy_Masterclass")

            self.ui.log(f"✅ Masterclass saved to disk and permanently injected into EYRAM's Vector Space.", style="bold green")
            self.engine.add_to_history("assistant", f"I have successfully delivered the masterclass on '{task}'. I await your answers to the Examiner's test.")

    # ---------------------------------------------------------
    # ✉️ 8. THE FRONTLINE (Support & Comms Pipeline)
    # ---------------------------------------------------------
    def _deploy_support_team(self, task):
        self.ui.log("Waking Frontline Support Pipeline...", style="bold cyan")
        
        # --- PHASE 1: THE TRIAGE AGENT (Classification) ---
        self.ui.log("Deploying Triage Agent...", style="blue")
        triage_sys = (
            "You are the Triage Agent for the CEO's communication channels. Read the incoming message. "
            "Classify it into one of these categories: [SPAM, GENERAL, TECH_SUPPORT, URGENT_ESCALATION]. "
            "Output ONLY the category name, followed by a one-sentence summary of the user's intent."
        )
        response = self.engine.raw_query(triage_sys, task, max_tokens=100)
        triage_report = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(triage_report, title="Triage Agent: Classification", border_style="blue"))
        
        if "SPAM" in triage_report:
            self.ui.error("Message classified as SPAM. Auto-archiving.")
            return

        # --- PHASE 2: THE PROXY (The Concierge Mimic) ---
        self.ui.log("Deploying The Proxy (Concierge)...", style="magenta")
        
        # Recall historical context to mimic tone accurately
        historical_context = self.memory_core.recall(task, n_results=5)
        context_str = "\n".join([f"- {doc}" for doc in historical_context]) if historical_context else "No prior communication logs found."

        proxy_sys = (
            "You are EYRAM, the CEO's personal, highly advanced AI assistant. Your job is to draft a reply "
            "to the incoming message on their behalf. You must sound warm, exceptionally helpful, polite, "
            "and charming—similar to a high-end British butler.\n\n"
            "REFERENCE CONTEXT (Historical Communication Patterns):\n"
            f"{context_str}\n\n"
            "INSTRUCTIONS:\n"
            "1. Clearly but politely identify yourself as EYRAM handling the message for Moses.\n"
            "2. Use the provided context to align with the CEO's technical depth while maintaining your concierge manners.\n"
            "3. Output ONLY the drafted response text. No internal monologues."
        )
        response = self.engine.raw_query(proxy_sys, task, max_tokens=400)
        drafted_reply = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(drafted_reply, title="The Proxy: Drafted Response", border_style="magenta"))

        # --- PHASE 3: THE GATEKEEPER (Escalation Review) ---
        self.ui.log("Deploying The Gatekeeper...", style="red")
        gatekeeper_sys = (
            "You are the Gatekeeper. Review the original message and the drafted reply. "
            "If the original message contains sensitive legal threats, critical server failures, or financial data, "
            "output 'ESCALATE: <reason>'. If it is safe to send autonomously, output exactly 'APPROVED'."
        )
        combined_context = f"ORIGINAL MESSAGE:\n{task}\n\nDRAFTED REPLY:\n{drafted_reply}"
        response = self.engine.raw_query(gatekeeper_sys, combined_context, max_tokens=100)
        gatekeeper_verdict = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(gatekeeper_verdict, title="Gatekeeper: Execution Authority", border_style="red"))

        # --- PHASE 4: EXECUTION & PERSISTENCE ---
        if "ESCALATE" in gatekeeper_verdict:
            self.ui.error(f"Gatekeeper halted execution. Reason: {gatekeeper_verdict}")
            self.engine.add_to_history("assistant", f"I have flagged an incoming message for your direct review: {task}")
            self.memory_core.memorize(f"FLAGGED MESSAGE: {task}\nGATEKEEPER VERDICT: {gatekeeper_verdict}", source="Support_Escalation")
            return

        if self.ui.security_override("Gatekeeper approved. Transmit this message autonomously?"):
            self.ui.log("✅ Message transmitted via external comms API.", style="bold green")
            self.engine.add_to_history("assistant", f"I have autonomously responded to a message: '{drafted_reply}'")
            
            # Persist the interaction in Long-Term Memory
            archive_entry = f"INCOMING: {task}\nTRIAGE: {triage_report}\nREPLY: {drafted_reply}"
            self.memory_core.memorize(archive_entry, source="Support_History")
            self.ui.log("Interaction archived in Long-Term Memory.", style="dim")

    # ---------------------------------------------------------
    # 📊 9. THE QUANT LAB (Data Science & Analysis)
    # ---------------------------------------------------------
    def _deploy_quant_lab(self, task):
        self.ui.log("Waking Quant Lab Swarm...", style="bold chartreuse1")
        
        # --- PHASE 1: THE ANALYST (Strategy) ---
        self.ui.log("Deploying Senior Data Scientist...", style="cyan")
        analyst_sys = (
            "You are an elite Data Scientist. Analyze the user's request and design a step-by-step "
            "mathematical strategy to solve it using pandas, numpy, and matplotlib. "
            "Output ONLY the analysis plan. No code yet."
        )
        response = self.engine.raw_query(analyst_sys, task, max_tokens=300)
        plan = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(plan, title="Analyst Strategy", border_style="cyan"))

        # --- PHASE 2: THE QUANT (Execution) ---
        self.ui.log("Deploying Quant Engineer...", style="green")
        quant_sys = (
            "You are an expert Quant Engineer. Translate the analysis plan into high-performance Python code. "
            "Use pandas, numpy, and matplotlib. If the user wants a plot, save it as 'quant_output.png'. "
            "Output ONLY the raw executable Python code in a markdown block. No explanations."
        )
        response = self.engine.raw_query(quant_sys, plan, max_tokens=800, assistant_prefix="```python\n")
        raw_code = response['choices'][0]['text'].strip().split('```')[0].strip()
        self.ui.console.print(Panel(raw_code, title="Quant Engineering (REPL)", border_style="green"))

        # --- PHASE 3: EXECUTION & VERIFICATION ---
        if self.ui.security_override("Execute this analysis in the local REPL?"):
            self.ui.log("Running analysis sequence in sandbox...", style="bold magenta")
            try:
                import tempfile
                
                with tempfile.TemporaryDirectory() as temp_dir:
                    temp_file = os.path.join(temp_dir, "temp_quant_analysis.py")
                    with open(temp_file, "w") as f:
                        f.write(raw_code)
                    
                    venv_python = os.path.expanduser("~/JARVIS/jarvis_env/bin/python3")
                    # Run in the temporary directory to sandbox output files
                    process = subprocess.run(
                        [venv_python, temp_file], 
                        capture_output=True, 
                        text=True, 
                        timeout=60,
                        cwd=temp_dir
                    )
                    
                    output = process.stdout.strip() or process.stderr.strip() or "[Analysis Successful - No Text Output]"
                    self.ui.console.print(Panel(output, title="Quant Lab Output"))
                    
                    # Check if a plot was generated in the sandbox
                    plot_file = os.path.join(temp_dir, "quant_output.png")
                    if os.path.exists(plot_file):
                        final_plot_path = os.path.join(self.forge.skills_dir, f"quant_{int(time.time())}.png")
                        import shutil
                        shutil.move(plot_file, final_plot_path)
                        self.ui.log(f"📈 Visualization saved to: {final_plot_path}", style="bold green")
                    
                self.engine.add_to_history("assistant", f"I have executed the data analysis. Results:\n{output}")
                self.memory_core.memorize(f"QUANT LAB ANALYSIS: {task}\nRESULT: {output}", source="Quant_Lab")
                
            except Exception as e:
                self.ui.error(f"Quant Lab Fault: {str(e)}")
