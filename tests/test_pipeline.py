"""Offline tests for Prompt Pipeline."""
import json
import os
import sys
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import modules under test
from prompt_builder import PromptBuilder
from qa_gate import QAGate


def test_schema_validates_good_job():
    """Schema accepts a well-formed job."""
    from schemas.job.schema.json import JobSchema
    
    job = {
        "job_id": "test-001",
        "subject": "young student",
        "positive_prompt": "portrait of young student, university setting",
        "negative_prompt": "deformed, blurry, watermark",
        "camera_lock": True,
        "qa_checks": {
                    }
    }
    
    schema = JobSchema()
    result = schema.validate(job)
    assert result["job_id"] == "test-001"


def test_schema_rejects_missing_fields():
    """Schema rejects incomplete jobs."""
    from schemas.job.schema.json import JobSchema
    
    job = {"job_id": "incomplete"}  # missing required fields
    
    schema = JobSchema()
    try:
        schema.validate(job)
        assert False, "Should have raised ValidationError"
    except Exception as e:
        assert "required" in str(e).lower()


def test_prompt_builder_fallback():
    """Prompt builder falls back to mock mode when API is unreachable."""
    with mock.patch('requests.post') as mock_post:
        from requests.exceptions import ConnectionError
        
        # Simulate connection failure
        mock_post.side_effect = ConnectionError("Connection refused")
        
        builder = PromptBuilder()
        result = builder.generate_prompts(
            subject="student",
            scene="university library"
        )
        
        assert "positive_prompt" in result
        assert "negative_prompt" in result


def test_qa_rejection_retry():
    """QA gate returns retry payload when image fails quality checks."""
    qa = QAGate()
    
    # Simulate poor quality metrics
    metrics = {
        "symmetry_score": 0.3,  # below threshold
        "blur_score": 0.8,      # high blur
        "watermark_detected": True
    }
    
    result = qa.check(metrics)
    assert result["rejected"] == True
    assert "retry_payload" in result


def test_dry_run_queue_payload():
    """Dry-run mode returns queue payload without actual API call."""
    from comfy_client import ComfyClient
    
    client = ComfyClient(dry_run=True)
    
    job = {
        "job_id": "dry-001",
        "positive_prompt": "test prompt",
        "negative_prompt": "deformed, blurry"
    }
    
    result = client.queue_job(job)
    assert result["queued"] == False  # dry-run doesn't actually queue
    assert "payload" in result


if __name__ == "__main__":
    import unittest
    
    class TestPipeline(unittest.TestCase):
        def test_schema_validates_good_job(self):
            test_schema_validates_good_job()
        
        def test_schema_rejects_missing_fields(self):
            test_schema_rejects_missing_fields()
        
        def test_prompt_builder_fallback(self):
            test_prompt_builder_fallback()
        
        def test_qa_rejection_retry(self):
            test_qa_rejection_retry()
        
        def test_dry_run_queue_payload(self):
            test_dry_run_queue_payload()
    
    unittest.main()
