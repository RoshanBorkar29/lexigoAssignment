from langgraph.graph import(
    StateGraph,START,END,
)

from app.graph.state import GraphState


from app.graph.nodes import (
    retrieve_node,
    check_evidence_node,
    reformulate_query_node,
    generate_answer_node,
    generate_refusal_node,
    route_after_evidence_check,
)
MAX_RETRIES=2

def build_graph():
    graph=StateGraph(GraphState)
    graph.add_node(
        "retrieve",
        retrieve_node,
    )

    graph.add_node(
        "check_evidence",
        check_evidence_node,
    )

    graph.add_node(
        "reformulate",
        reformulate_query_node,
    )

    graph.add_node(
        "generate",
        generate_answer_node,
    )

    graph.add_node(
        "refuse",
        generate_refusal_node,
    )
    graph.add_edge(
        START,"retrieve",
    )
    graph.add_edge(
        "retrieve",
        "check_evidence",
    )
    graph.add_conditional_edges(
        "check_evidence",
        route_after_evidence_check,
        {
            "generate":"generate",
            "retry":"reformulate",
            "refuse":"refuse",
        },
    )
    graph.add_edge("reformulate","retrieve")## this creates retry loop chec->reformulate->retrieve->check
    graph.add_edge("generate",END,)## this generate answers and ends the graph/loop
    graph.add_edge("refuse",END,)

    return graph.compile()## this executes the whole graphs!!