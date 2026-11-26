"""The LangGraph state graph. Reading this file shows the whole business workflow.

    START -> ocr -> process_text -> assess_halal -> reason_ingredients (LLM review)
          -> save_assessment -+-> categorize (Halal)
                                                                     +-> reject_non_halal -> END
                                                                     +-> open_verification -> await_staff (PAUSE)
                                                                           -> record_decision -+-> categorize (Approved)
                                                                                               +-> reject_after_review -> END
    categorize -> market -> recommend -> save_results -> END
    any stage error -> fail -> END
"""
from langgraph.graph import END, START, StateGraph

from .nodes import Services, build_nodes
from .routing import ok_or_fail, route_after_assessment, route_after_decision
from .state import WorkflowState


def build_graph(services: Services, repo, recommender, checkpointer):
    n = build_nodes(services, repo, recommender)
    g = StateGraph(WorkflowState)
    for name, fn in n.items():
        g.add_node(name, fn)

    g.add_edge(START, "ocr")
    g.add_conditional_edges("ocr", ok_or_fail("process_text"), ["process_text", "fail"])
    g.add_conditional_edges("process_text", ok_or_fail("assess_halal"), ["assess_halal", "fail"])
    g.add_conditional_edges("assess_halal", ok_or_fail("reason_ingredients"), ["reason_ingredients", "fail"])
    g.add_conditional_edges("reason_ingredients", ok_or_fail("save_assessment"), ["save_assessment", "fail"])
    g.add_conditional_edges("save_assessment", route_after_assessment,
                            ["categorize", "reject_non_halal", "open_verification", "fail"])

    g.add_conditional_edges("open_verification", ok_or_fail("await_staff"), ["await_staff", "fail"])
    g.add_edge("await_staff", "record_decision")
    g.add_conditional_edges("record_decision", route_after_decision,
                            ["categorize", "reject_after_review", "fail"])

    g.add_conditional_edges("categorize", ok_or_fail("market"), ["market", "fail"])
    g.add_conditional_edges("market", ok_or_fail("recommend"), ["recommend", "fail"])
    g.add_conditional_edges("recommend", ok_or_fail("save_results"), ["save_results", "fail"])
    g.add_conditional_edges("save_results", ok_or_fail(END), [END, "fail"])

    g.add_edge("reject_non_halal", END)
    g.add_edge("reject_after_review", END)
    g.add_edge("fail", END)
    return g.compile(checkpointer=checkpointer)
