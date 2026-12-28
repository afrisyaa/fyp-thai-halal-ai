from types import SimpleNamespace
from unittest.mock import Mock, patch

import app

SETTINGS = SimpleNamespace(allowed_image_extensions=(".jpg",), max_image_bytes=1000, reasoning_enabled=True)
UNSURE = [{"ingredient": "corn grits", "status": "Doubtful", "confidence": 40.0, "source": "svm_low_confidence"}]
CLEARED = [{**UNSURE[0], "status": "Halal", "source": "llm_cleared", "llm_reason": "Made from corn."}]


def run(tmp_path, reasoner, settings=SETTINGS):
    image = tmp_path / "label.jpg"
    image.write_bytes(b"x")
    market = {"category": "Snack", "market_analysis": {}, "recommendation": {}}
    with (
        patch.object(app, "get_settings", return_value=settings),
        patch.object(app.adapters, "make_ocr", return_value=lambda path: "thai"),
        patch.object(app.adapters, "make_text_processor", return_value=lambda raw, name: ("corn", ["corn grits"])),
        patch.object(app.adapters, "make_classifier", return_value=lambda items: UNSURE),
        patch.object(app, "build_reasoner", reasoner),
        patch.object(app, "run_market_analysis", return_value=market),
    ):
        return app.analyze(app.AnalyzeRequest(product_name="Chips", image_path=str(image)))


def test_llm_review_is_used_before_the_product_status_is_decided(tmp_path):
    result = run(tmp_path, Mock(return_value=lambda name, results: CLEARED))
    assert result["ai_status"] == "Halal"
    assert result["ingredient_results"][0]["llm_reason"] == "Made from corn."


def test_rule_results_are_kept_when_the_llm_is_not_available(tmp_path):
    result = run(tmp_path, Mock(side_effect=RuntimeError("no key")))
    assert result["ai_status"] == "Doubtful"
    assert result["ingredient_results"] == UNSURE


def test_review_can_be_switched_off(tmp_path):
    reasoner = Mock()
    off = SimpleNamespace(**{**vars(SETTINGS), "reasoning_enabled": False})
    assert run(tmp_path, reasoner, off)["ai_status"] == "Doubtful"
    reasoner.assert_not_called()
