"""Prompt builder module for generating structured prompts."""

import json
from typing import Optional, Dict


class PromptBuilder:
    """Generates positive/negative prompts via local LLM or mock fallback."""

    def __init__(self, api_url: str = "http://127.0.0.1:1234/v1/chat/completions"):
        self.api_url = api_url

    def generate(self, subject: str) -> Dict[str, str]:
        """Generate prompts for a given subject."""
        try:
            return self._generate_via_llm(subject)
        except Exception:
            return self._mock_generate(subject)

    def _generate_via_llm(self, subject: str) -> Dict[str, str]:
        """Call local LLM API to generate prompts."""
        import urllib.request
        import urllib.error

        system = (
            "You are a prompt engineer for Stable Diffusion / ComfyUI. "
            "Generate structured positive and negative prompts."
        )

        user_prompt = f"""Subject: {subject}

Return JSON with fields:
- positive_prompt: detailed description of desired image
- negative_prompt: constraints including eye/anatomy issues, watermarks, forbidden tokens
- pose_variation: controlled pose variation instruction
"""

        payload = json.dumps({
            "model": "local",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 512
        }).encode()

        req = urllib.request.Request(
            self.api_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(req) as resp:
            response = json.loads(resp.read())
            content = response["choices"][0]["message"]["content"]
            return json.loads(content)

    def _mock_generate(self, subject: str) -> Dict[str, str]:
        """Mock fallback when LLM is unreachable."""
        return {
            "positive_prompt": f"high quality portrait of {subject}, detailed features, professional lighting",
            "negative_prompt": (
                "bad anatomy, extra limbs, missing eyes, deformed hands, "
                "watermark, signature, text, blurry, low resolution"
            ),
            "pose_variation": "neutral pose with slight head turn"
        }


def build_prompts(subject: str) -> Dict[str, str]:
    """Convenience function to generate prompts."""
    builder = PromptBuilder()
    return builder.generate(subject)
