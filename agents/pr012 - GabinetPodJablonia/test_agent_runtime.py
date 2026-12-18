"""PR012 draft configuration safety checks; no LiveKit credentials required."""
import ast
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent

class AgentConfigurationTests(unittest.TestCase):
    def test_worker_uses_approved_pr012_configuration(self):
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        self.assertIs(settings["clinic_approved"], True)
        self.assertEqual(settings["livekit"]["agent_name"], "pr012-gabinet-pod-jablonia")
        source = (ROOT / "agent.py").read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn('raise RuntimeError("CLINIC_CONFIGURATION_NOT_APPROVED")', source)
        self.assertLess(source.index('raise RuntimeError("CLINIC_CONFIGURATION_NOT_APPROVED")'), source.index('AgentServer('))

    def test_approved_facts_match_pr012_faq(self):
        prompt = (ROOT / "prompt.md").read_text(encoding="utf-8")
        facts = prompt.split("<approved_clinic_facts>")[1].split("</approved_clinic_facts>")[0].strip()
        faq = (ROOT / "KB_PR012_Gabinet pod Jablonia_v2.md").read_text(encoding="utf-8").strip()
        self.assertEqual(faq, facts)
        self.assertIn("728 256 180", facts)
        self.assertIn("Dańków 3", facts)
        self.assertNotIn("Tatravet", prompt)
        self.assertNotIn("Zakopane", facts)

    def test_prompt_supports_one_fictional_booking_without_calendar_tools(self):
        prompt = (ROOT / "prompt.md").read_text(encoding="utf-8")
        self.assertIn("Fictional demonstration calendar", prompt)
        self.assertIn("Monday through Friday: 13:00, 16:00, 18:30", prompt)
        self.assertIn("Saturday and Sunday: 10:30, 12:00, 13:30", prompt)
        self.assertIn("Allow at most one fictional booking per call", prompt)
        self.assertIn("exists only in the current conversation", prompt)
        self.assertIn("has not been sent to the clinic", prompt)
        self.assertIn("Do not use a tool or claim that a real calendar was changed", prompt)
        self.assertNotIn("You cannot check availability, book, confirm, change or cancel appointments.", prompt)
        self.assertNotIn("Never offer appointment slots or claim that an appointment was booked", prompt)
        self.assertNotIn("Never offer calendar slots or claim any appointment action succeeded.", prompt)

if __name__ == "__main__":
    unittest.main()
