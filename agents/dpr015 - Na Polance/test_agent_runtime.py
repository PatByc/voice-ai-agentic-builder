import asyncio
import os
import unittest
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import PropertyMock, patch

for name in ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"):
    os.environ.setdefault(name, "test-only")

from agent import (  # noqa: E402
    APPROVED_FACTS,
    DemoAssistant,
    _first_message_for_now,
    _gpt_live_model,
    _is_terminal_farewell,
    _sip_caller_number,
    config,
)
from livekit import rtc  # noqa: E402


class AgentRuntimeTests(unittest.TestCase):
    def test_direct_gpt_live_has_no_backend_model(self) -> None:
        with patch("agent.inference.DuplexModel") as model_factory:
            _gpt_live_model()
        self.assertEqual("openai/gpt-live-1", model_factory.call_args.kwargs["model"])
        self.assertEqual("cedar", model_factory.call_args.kwargs["voice"])
        options = model_factory.call_args.kwargs["extra_kwargs"]
        self.assertEqual({"delegation": "client"}, options)
        self.assertNotIn("responses_options", options)
        self.assertIsNone(config["backend_model"])

    def test_prompt_injected_website_scaffold_and_no_tools(self) -> None:
        assistant = DemoAssistant()
        self.assertEqual([], assistant.tools)
        self.assertIn("# Podstawowe informacje", APPROVED_FACTS)
        self.assertIn("# Podstawowe informacje", APPROVED_FACTS)
        self.assertIn("# Kontakt", assistant.instructions)
        self.assertGreaterEqual(APPROVED_FACTS.count("## "), 5)
        self.assertNotIn("[TBD", assistant.instructions)
        self.assertNotIn("{{APPROVED_WEBSITE_FACTS}}", assistant.instructions)
        self.assertNotIn("Cascaded RAG Addendum", assistant.instructions)
        self.assertNotIn("GPT-Live Backend Addendum", assistant.instructions)

    def test_unexpected_delegation_gets_direct_answer_guidance(self) -> None:
        callbacks = {}
        commentary = []

        class FakeDuplexSession:
            def on(self, name):
                def register(callback):
                    callbacks[name] = callback
                    return callback
                return register

            def append_commentary(self, text, delegation_id):
                commentary.append((text, delegation_id))

        assistant = DemoAssistant()
        fake = FakeDuplexSession()
        with patch.object(DemoAssistant, "duplex_session", new_callable=PropertyMock) as duplex:
            duplex.return_value = fake
            asyncio.run(assistant.on_enter())
            callbacks["delegation_created"](SimpleNamespace(id="delegation-1"))
        self.assertEqual("delegation-1", commentary[0][1])
        self.assertIn("Answer directly", commentary[0][0])

    def test_greeting_uses_warsaw_hour(self) -> None:
        self.assertTrue(
            _first_message_for_now(datetime(2026, 11, 29, 5, 0, tzinfo=UTC)).startswith(
                "Dzień dobry, tutaj demonstracyjny wirtualny asystent"
            )
        )
        self.assertTrue(
            _first_message_for_now(datetime(2026, 11, 29, 17, 0, tzinfo=UTC)).startswith(
                "Dobry wieczór, tutaj demonstracyjny wirtualny asystent"
            )
        )

    def test_farewell_detection(self) -> None:
        self.assertTrue(_is_terminal_farewell("Dziękujemy za kontakt. Do widzenia."))
        self.assertFalse(_is_terminal_farewell("Czy mogę jeszcze w czymś pomóc?"))

    def test_sip_number_validation(self) -> None:
        sip_kind = rtc.ParticipantKind.PARTICIPANT_KIND_SIP
        self.assertEqual(
            "+48123456789",
            _sip_caller_number(
                SimpleNamespace(
                    kind=sip_kind,
                    identity="sip_+48123456789",
                    attributes={"sip.phoneNumber": "invalid"},
                )
            ),
        )


if __name__ == "__main__":
    unittest.main()
