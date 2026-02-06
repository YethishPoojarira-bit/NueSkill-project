"""
Generate LangGraph workflow diagram.
Creates a visual representation of the conversation graph and saves it as an image.
"""
import os
from pathlib import Path
from app.core.graph import create_conversation_graph


def generate_graph_diagram():
    """
    Generate and save the LangGraph workflow diagram.
    
    Creates a visual representation of the conversation graph showing:
    - All nodes (preprocessing, guardrail, router, llm_node, course_recommendation, assessment_results)
    - Edges and conditional routing
    - Flow from entry point to END
    
    The diagram is saved as 'conversation_graph.png' in the 'flow_image' folder.
    """
    # Create the conversation graph
    print("Creating conversation graph...")
    graph = create_conversation_graph()
    
    # Create flow_image directory if it doesn't exist
    output_dir = Path(__file__).parent / "flow_image"
    output_dir.mkdir(exist_ok=True)
    
    output_path = output_dir / "conversation_graph.png"
    
    print(f"Generating graph diagram...")
    
    try:
        # Generate the graph image using the built-in mermaid rendering
        graph_image = graph.get_graph().draw_mermaid_png()
        
        # Save the image
        with open(output_path, "wb") as f:
            f.write(graph_image)
        
        print(f"✅ Graph diagram saved successfully to: {output_path}")
        print(f"📊 Visual representation of the LangGraph conversation workflow")
        print("\nWorkflow overview:")
        print("  1. preprocessing → Validate and sanitize input")
        print("  2. guardrail_node → Validate intent and block irrelevant/unsafe messages")
        print("  3. router → Context-aware LLM routing with intelligent clarification handling")
        print("  4. Conditional routing:")
        print("     - course_recommendation → RAG-powered course search")
        print("     - assessment_results → Fetch assessment results from backend API")
        print("     - llm_node → General chat response")
        print("     - end → Exit conversation")
        print("  5. END → Conversation turn complete")
        
    except Exception as e:
        print(f"❌ Error generating graph diagram: {str(e)}")
        print("\nNote: Graph visualization requires additional dependencies.")
        print("Install with: pip install pygraphviz or pip install grandalf")
        raise


if __name__ == "__main__":
    generate_graph_diagram()
