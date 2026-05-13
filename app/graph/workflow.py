try:
    from langgraph.graph import END, START, StateGraph
except ModuleNotFoundError:  # pragma: no cover - fallback for test environments without langgraph
    START = "__start__"
    END = "__end__"

    class _CompiledGraph:
        def __init__(self, nodes, edges, conditional_edges):
            self._nodes = nodes
            self._edges = edges
            self._conditional_edges = conditional_edges

        def invoke(self, payload):
            state = dict(payload)
            current = self._edges[START]
            while current != END:
                updates = self._nodes[current](state)
                if updates:
                    state.update(updates)
                if current in self._conditional_edges:
                    router, branches = self._conditional_edges[current]
                    current = branches[router(state)]
                else:
                    current = self._edges[current]
            return state

    class StateGraph:
        def __init__(self, _state_type):
            self._nodes = {}
            self._edges = {}
            self._conditional_edges = {}

        def add_node(self, name, fn):
            self._nodes[name] = fn

        def add_edge(self, source, target):
            self._edges[source] = target

        def add_conditional_edges(self, source, router, branches):
            self._conditional_edges[source] = (router, branches)

        def compile(self):
            return _CompiledGraph(self._nodes, self._edges, self._conditional_edges)

from app.graph.nodes import build_nodes
from app.graph.state import AgentState


INTENT_ROUTES = {
    "info_obat": "load_medicine_data",
    "jadwal_dokter": "load_schedule_data",
    "info_klinik": "load_clinic_data",
    "pendaftaran_pasien": "prepare_registration",
    "out_of_scope_medical": "fallback_response",
    "fallback": "fallback_response",
}


def build_workflow(
    *,
    classifier,
    medicine_repository,
    doctor_repository,
    clinic_repository,
    registration_service,
    response_generator,
    safety_guard,
):
    nodes = build_nodes(
        classifier=classifier,
        medicine_repository=medicine_repository,
        doctor_repository=doctor_repository,
        clinic_repository=clinic_repository,
        registration_service=registration_service,
        response_generator=response_generator,
        safety_guard=safety_guard,
    )

    def route_intent(state):
        if state.get("error"):
            return "error"
        intent = state.get("intent", "fallback")
        if intent in INTENT_ROUTES:
            return intent
        return "fallback"

    def route_after_load(state):
        return "error" if state.get("error") else "generate_response"

    def route_after_prepare_registration(state):
        if state.get("error"):
            return "error"
        if not state.get("missing_fields"):
            return "save_registration"
        return "done"

    def route_after_generate_response(state):
        return "error" if state.get("error") else "done"

    def route_after_save_registration(state):
        return "error" if state.get("error") else "done"

    graph = StateGraph(AgentState)
    for name, fn in nodes.items():
        graph.add_node(name, fn)

    graph.add_edge(START, "classify_intent")

    graph.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            **INTENT_ROUTES,
            "error": "error_response",
        },
    )

    graph.add_conditional_edges(
        "load_medicine_data",
        route_after_load,
        {
            "generate_response": "generate_response",
            "error": "error_response",
        },
    )
    graph.add_conditional_edges(
        "load_schedule_data",
        route_after_load,
        {
            "generate_response": "generate_response",
            "error": "error_response",
        },
    )
    graph.add_conditional_edges(
        "load_clinic_data",
        route_after_load,
        {
            "generate_response": "generate_response",
            "error": "error_response",
        },
    )

    graph.add_conditional_edges(
        "prepare_registration",
        route_after_prepare_registration,
        {
            "save_registration": "save_registration",
            "done": END,
            "error": "error_response",
        },
    )

    graph.add_conditional_edges(
        "generate_response",
        route_after_generate_response,
        {
            "done": END,
            "error": "error_response",
        },
    )
    graph.add_conditional_edges(
        "save_registration",
        route_after_save_registration,
        {
            "done": END,
            "error": "error_response",
        },
    )
    graph.add_edge("fallback_response", END)
    graph.add_edge("error_response", END)

    return graph.compile()
