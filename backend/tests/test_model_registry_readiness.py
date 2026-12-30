"""Keep the AI model registry honest about deployment readiness."""

from backend.app.model_registry import OPEN_SOURCE_MODEL_MANIFEST


def test_premium_qwen_candidate_is_pinned_but_not_claimed_live():
    model = next(item for item in OPEN_SOURCE_MODEL_MANIFEST if item.id == "llm-primary-moe")
    assert model.repo_id == "Qwen/Qwen4-35B-A3B"
    assert model.revision != "PIN_COMMIT_SHA_BEFORE_DOWNLOAD"
    assert model.license == "Apache-2.0"
    assert model.status == "CANDIDATE_NOT_DOWNLOADED"
    assert model.min_ram_gb_estimate >= 160


def test_all_model_entries_are_explicitly_non_deployed_until_proven():
    for model in OPEN_SOURCE_MODEL_MANIFEST:
        assert model.status in {
            "CANDIDATE_NOT_DOWNLOADED",
            "HELD_LICENSE_REVIEW",
        }
