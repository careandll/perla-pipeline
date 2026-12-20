"""ComfyUI prompt queue submitter with dry-run support."""

import requests
from typing import Optional, Dict


class ComfyClient:
    """Optional ComfyUI /prompt queue submitter with dry-run support."""

    def __init__(self, base_url: str = "http://127.0.0.1:8188", dry_run: bool = False):
        self.base_url = base_url
        self.dry_run = dry_run

    def submit_prompt(self, job_id: str, positive_prompt: str, negative_prompt: str) -> Dict:
        """Submit prompt to ComfyUI queue."""
        payload = {
            "job_id": job_id,
            "positive_prompt": positive_prompt,
            "negative_prompt": negative_prompt,
            "dry_run": self.dry_run
        }

        if self.dry_run:
            return self._build_dryrun_response(payload)

        try:
            response = requests.post(
                f"{self.base_url}/api/v1/prompt/queue",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ConnectionError):
            # Fallback to dry-run mode on connection failure
            return self._build_dryrun_response(payload)

    def _build_dryrun_response(self, payload: Dict) -> Dict:
        """Build dry-run response."""
        return {
            "job_id": payload["job_id"],
            "dry_run": True,
            "payload": payload,
            "status": "dry_run_complete"
        }


def submit_to_queue(job_id: str, positive_prompt: str, negative_prompt: str, dry_run: bool = False) -> Dict:
    """Convenience function to submit prompt to queue."""
    client = ComfyClient(dry_run=dry_run)
    return client.submit_prompt(job_id, positive_prompt, negative_prompt)
