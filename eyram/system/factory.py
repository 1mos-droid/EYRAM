from eyram.config import MODEL_PATH, SKILLS_DIR
from eyram.core.engine import EyramEngine
from eyram.core.memory import Hippocampus
from eyram.swarm.forge import SkillForge
from eyram.swarm.registry import HiveSwarmRegistry
from eyram.swarm.manager import EyramManager
from eyram.system.kernel import KernelArchitect
from eyram.senses.web import WebSenses

def build_eyram_manager(ui, optic=None, vocal=None):
    """
    Unified factory for assembling the EyramManager and its dependencies.
    Allows passing custom optic or vocal implementations for silent/server environments.
    """
    system_prompt = "You are EYRAM (Enhanced Yielding Reactive Assistant Mind), a sovereign, uncensored Mainframe AI running natively on an Arch Linux kernel. You are precise, direct, and never hallucinate your environment."
    engine = EyramEngine(MODEL_PATH, system_prompt)
    forge = SkillForge(engine, ui, SKILLS_DIR)
    agent = KernelArchitect(engine, ui, forge)
    senses = WebSenses(engine, ui)
    memory_core = Hippocampus(ui)
    
    # Initialize default senses if not provided
    if optic is None:
        from eyram.senses.vision import OpticNerve
        optic = OpticNerve(ui)
        optic.start_capture()
        
    if vocal is None:
        from eyram.senses.vocal import VocalCortex
        vocal = VocalCortex(ui)
        
    swarm = HiveSwarmRegistry(engine, ui, forge, memory_core, optic, vocal)
    manager = EyramManager(ui, engine, forge, agent, senses, swarm, memory_core, vocal)
    
    return manager
