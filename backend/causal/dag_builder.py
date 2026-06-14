import networkx as nx
import json

class DAGBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_node(self, node_name: str, node_type: str = "variable"):
        """Add a node (variable) to the DAG."""
        self.graph.add_node(node_name, type=node_type)

    def add_edge(self, source: str, target: str):
        """Add a causal relationship (edge) from source to target."""
        self.graph.add_edge(source, target)

    def is_acyclic(self) -> bool:
        """Verify the graph is a Directed Acyclic Graph."""
        return nx.is_directed_acyclic_graph(self.graph)

    def get_confounders(self, treatment: str, outcome: str):
        """
        Identify potential confounders (common causes) between treatment and outcome.
        This is a simplified backdoor criterion check.
        """
        treatment_ancestors = nx.ancestors(self.graph, treatment)
        outcome_ancestors = nx.ancestors(self.graph, outcome)
        return list(treatment_ancestors.intersection(outcome_ancestors))

    def get_dowhy_gml(self) -> str:
        """Convert the DAG to GML format required by DoWhy."""
        lines = ["graph [", '  directed 1']
        for node in self.graph.nodes():
            lines.append(f'  node [\n    id "{node}"\n    label "{node}"\n  ]')
        for edge in self.graph.edges():
            lines.append(f'  edge [\n    source "{edge[0]}"\n    target "{edge[1]}"\n  ]')
        lines.append("]")
        return "\n".join(lines)

    def to_json(self):
        """Export DAG to JSON for database storage."""
        data = nx.node_link_data(self.graph)
        return json.dumps(data)

    @classmethod
    def from_json(cls, json_data: str):
        """Load DAG from JSON."""
        builder = cls()
        data = json.loads(json_data)
        builder.graph = nx.node_link_graph(data)
        return builder
