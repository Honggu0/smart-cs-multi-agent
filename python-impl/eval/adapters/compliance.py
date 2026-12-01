from agents.compliance_checker import ComplianceCheckerAgent
from agents.supervisor import SupervisorNode
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.schemas import Case, Observation
from memory.working_memory import WorkingMemory


async def execute(case: Case) -> Observation:
    inputs = case.inputs
    llm = FakeLLM(inputs["outputs"])
    checker = ComplianceCheckerAgent(llm)
    state = initial_state("fixture user request")
    content = inputs.get("content", "fixture ordinary reply")
    state["sub_results"] = {} if inputs.get("empty_business_content") else {"business": content}
    result = await checker.process(state)
    passed = result["compliance_passed"]
    detail = result["sub_results"].get("compliance", {})
    # Exercise actual boolean branching in synthesize, not a Pydantic bool coercion.
    synthesized = await SupervisorNode(llm, WorkingMemory()).synthesize_response(result)
    llm.assert_consumed()
    rule = await checker.rule_check(content) if not inputs.get("empty_business_content") else None
    return Observation(
        observed={
            "passed_value": passed,
            "passed_type": type(passed).__name__,
            "passed_truthy": bool(passed),
            "risk_level": detail.get("risk_level"),
            "violation_count": len(detail.get("violations", [])),
            "llm_call_count": len(llm.calls),
            "business_reply_returned": synthesized["final_response"] == content,
            "returned_status": detail.get("status"),
            "business_content_in_agent_result": content in str(result["sub_results"])
            if content.strip()
            else False,
        },
        raw={
            "llm_calls": llm.calls,
            "state": state_snapshot(result),
            "synthesized": state_snapshot(synthesized),
            "rule_result": rule.model_dump(mode="json") if rule else None,
        },
    )
