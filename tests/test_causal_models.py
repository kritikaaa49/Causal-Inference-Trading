import pytest
from backend.causal.dag_builder import DAGBuilder

def test_dag_builder_confounders():
    """Test if DAGBuilder correctly identifies a confounder."""
    builder = DAGBuilder()
    
    # Add nodes
    builder.add_node("Market Regime")
    builder.add_node("Volatility")
    builder.add_node("Returns")
    
    # Add edges: Market Regime -> Volatility, Market Regime -> Returns
    # Volatility -> Returns
    builder.add_edge("Market Regime", "Volatility")
    builder.add_edge("Market Regime", "Returns")
    builder.add_edge("Volatility", "Returns")
    
    assert builder.is_acyclic() == True
    
    # Confounders between Volatility and Returns should be Market Regime
    confounders = builder.get_confounders("Volatility", "Returns")
    
    assert "Market Regime" in confounders
    assert len(confounders) == 1

def test_dag_builder_json_serialization():
    """Test serialization of DAG to JSON and back."""
    builder = DAGBuilder()
    builder.add_node("Treatment")
    builder.add_node("Outcome")
    builder.add_edge("Treatment", "Outcome")
    
    json_data = builder.to_json()
    new_builder = DAGBuilder.from_json(json_data)
    
    assert new_builder.is_acyclic() == True
    assert list(new_builder.graph.nodes()) == ["Treatment", "Outcome"]
    assert list(new_builder.graph.edges()) == [("Treatment", "Outcome")]
