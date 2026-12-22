from langgraph.graph import StateGraph, START, END
from src.llms.groqllm import GroqLLM
from src.state.blogstate import BlogState
from src.nodes.blog_node import BlogNode


class GraphBuilder:
    def __init__(self,llm):
        self.llm = llm
        self.graph = StateGraph(BlogState)
        self.blog_node_obj = BlogNode(self.llm)


    def build_language_graph(self):
        """
        build a Graph to generate blogs based on the topic and given language
        """
        # nodes
        self.graph.add_node("title_creation",self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation", self.blog_node_obj.content_generation)
        self.graph.add_node("hindi_translation", lambda state:self.blog_node_obj.translation({**state, "current_language" : "hindi"}))
        self.graph.add_node("french_translation", lambda state:self.blog_node_obj.translation({**state, "current_language" : "french"}))
        self.graph.add_node("route", self.blog_node_obj.route)


        # graph
        self.graph.add_edge(START, "title_creation")
        self.graph.add_edge("title_creation","content_generation")
        self.graph.add_edge("content_generation", "route")

        self.graph.add_conditional_edges(
            "route",
            self.blog_node_obj.route_decision,
            {
                "hindi" : "hindi_translation",
                "french" : "french_translation"
            },
        )
        self.graph.add_edge("hindi_translation", END),
        self.graph.add_edge("french_translation", END)

        return self.graph


    def build_topic_graph(self):
        """
        Build a Graph to generate blogs based on Topics
        """

        # nodes
        self.graph.add_node("title_creation",self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation", self.blog_node_obj.content_generation)

        # graph
        self.graph.add_edge(START, "title_creation")
        self.graph.add_edge("title_creation","content_generation")
        self.graph.add_edge("content_generation", END)

        return self.graph

    def setup_graph(self, usecase):
        if usecase == "topic":
            self.build_topic_graph()

        if usecase == "language":
            self.build_language_graph()

        return self.graph.compile()


# code for langsmith deployment

llm = GroqLLM().get_llm()

# graph_builder = GraphBuilder(llm)
# graph = graph_builder.build_topic_graph().compile()

graph_builder = GraphBuilder(llm)
graph = graph_builder.build_language_graph().compile()