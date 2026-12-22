from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

import app


def test_staff_approved_doubtful_product_runs_market_analysis():
    request = app.MarketAnalysisRequest(
        product_name="Rice Cracker",
        ingredient_text="rice flour, gelatin",
        ai_status="Doubtful",
        staff_approved=True,
        remarks="Gelatin source verified.",
    )
    market = {"marketability_score": 72.5}
    recommendation = {"text": "Consider a focused market launch."}
    categorize_fn = Mock(return_value="Snack")
    analyze_fn = Mock(return_value=market)
    recommender_fn = Mock(return_value=recommendation)
    with (
        patch.object(app.adapters, "make_categorizer", return_value=categorize_fn) as categorize,
        patch.object(app.adapters, "make_market_analyzer", return_value=analyze_fn) as analyze,
        patch.object(app, "get_settings", return_value=object()),
        patch.object(app, "build_recommender", return_value=recommender_fn),
    ):
        response = app.market_analysis(request)

    assert response == {
        "category": "Snack",
        "market_analysis": market,
        "recommendation": recommendation,
    }
    assert categorize.call_count == 1
    assert analyze.call_count == 1
    categorize_fn.assert_called_once_with("Rice Cracker", "rice flour, gelatin")
    analyze_fn.assert_called_once_with("rice flour, gelatin", "Snack")
    assert recommender_fn.call_args.args[0]["assessed_status"] == "Doubtful"
    assert recommender_fn.call_args.args[0]["verification"]["remarks"] == "Gelatin source verified."


@pytest.mark.parametrize(
    "ai_status,staff_approved",
    [("Halal", True), ("Doubtful", False)],
)
def test_market_analysis_endpoint_requires_staff_approved_doubtful_status(ai_status, staff_approved):
    request = app.MarketAnalysisRequest(
        product_name="Rice Cracker",
        ingredient_text="rice flour, gelatin",
        ai_status=ai_status,
        staff_approved=staff_approved,
    )

    with pytest.raises(HTTPException) as error:
        app.market_analysis(request)

    assert error.value.status_code == 422
