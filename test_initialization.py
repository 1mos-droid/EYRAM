import unittest
import os
from unittest.mock import MagicMock

# Ensure we're testing the local module
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from eyram.system.factory import build_eyram_manager
from eyram.config import MODEL_PATH
from agent_core import UI

class TestInitialization(unittest.TestCase):
    def test_build_eyram_manager_silent(self):
        """Tests that the factory can successfully assemble the system without crashing."""
        ui = UI()
        ui.log = MagicMock()
        ui.error = MagicMock()
        ui.console = MagicMock()
        
        # We use mocks for senses to avoid hardware bindings during tests
        mock_optic = MagicMock()
        mock_vocal = MagicMock()
        
        # Build it
        manager = build_eyram_manager(ui, optic=mock_optic, vocal=mock_vocal)
        
        self.assertIsNotNone(manager)
        self.assertIsNotNone(manager.engine)
        self.assertEqual(manager.engine.max_history, 5) # Default from config
        self.assertEqual(manager.vocal, mock_vocal)

if __name__ == '__main__':
    unittest.main()
