"""QA gate module for checking generated image metadata and metrics."""

from typing import Optional, Dict


class QAGate:
    """Quality assurance gate for prompt/image generation."""

    def __init__(self, symmetry_min: float = 0.85):
        self.symmetry_min = symmetry_min
        self.forbidden_tokens = [
            "watermark", "signature", "text", "logo", "brand"
        ]

    def check(self, job_id: str, metadata: Dict) -> Dict:
        """Check image metadata/metrics and return result."""
        issues = []

        # Check symmetry threshold
        if metadata.get("symmetry_score", 0) < self.symmetry_min:
            issues.append(f"Symmetry score {metadata.get('symmetry_score', 0)} below threshold")

        # Check for forbidden tokens in negative prompt
        neg_prompt = metadata.get("negative_prompt", "").lower()
        found_forbidden = [token for token in self.forbidden_tokens if token in neg_prompt]
        if found_forbidden:
            issues.append(f"Forbidden tokens found: {found_forbidden}")

        # Check anatomy constraints
        pos_prompt = metadata.get("positive_prompt", "")
        if any(word in pos_prompt.lower() for word in ["extra limb", "missing eye"]):
            issues.append("Anatomy constraint violation detected")

        return self._build_result(job_id, issues)

    def _build_result(self, job_id: str, issues: list) -> Dict:
        """Build result dictionary."""
        if not issues:
            return {
                "job_id": job_id,
                "status": "pass",
                "issues": []
            }

        return {
            "job_id": job_id,
            "status": "reject",
            "issues": issues,
            "retry_payload": self._build_retry(job_id)
        }

    def _build_retry(self, job_id: str) -> Dict:
        """Build retry payload with same job_id."""
        return {
            "job_id": job_id,
            "action": "regenerate",
            "reason": "qa_check_failed"
        }


def run_qa_check(job_id: str, metadata: Dict) -> Dict:
    """Convenience function to run QA check."""
    gate = QAGate()
    return gate.check(job_id, metadata)
