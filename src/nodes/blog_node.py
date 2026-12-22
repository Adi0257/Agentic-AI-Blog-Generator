from src.state.blogstate import BlogState
from langchain_core.messages import HumanMessage, SystemMessage
from src.state.blogstate import Blog

class BlogNode:
    def __init__(self,llm):
        self.llm = llm

    def title_creation(self, state:BlogState):
        """
        create the title for the blog
        """

        if "topic" in state and state["topic"]:
            prompt = """
            You are an expert blog content writer. use markdown formatting. Genarate a blog title for the {topic}. This title should be creative and SEO friendly
            """

            System_message = prompt.format(topic=state["topic"])
            response = self.llm.invoke(System_message)
            return {"blog" : {"topic" : response.content}}


        
    def content_generation(self, state:BlogState):
        if "topic" in state and state["topic"]:

            prompt = """
            You are an expert blog writer. Use markdown formatting. Generate a blog detailed content with detailed breakdown for the {topic}.
            """

            System_message = prompt.format(topic=state["topic"])
            response = self.llm.invoke(System_message)
            return {"blog" : {"title": state['blog']['topic'], "content" : response.content}}


    def translation(self, state:BlogState):
        """
        Translate the content to the specified language.
        """
        translation_prompt = """
        Translate the following blog content into {current_language}.
        - Maintain the original tone, style and formatting.
        - Adapt cultural references and idioms to be appropriate for {current_language}.
        - Return only the translated markdown content.

        ORIGINAL CONTENT:
        {blog_content}
        """

        blog_title = state["blog"].get("title", "")
        blog_content = state["blog"]["content"]

        title_msg = [
            HumanMessage(
                f"Translate the following blog title into {state['current_language']}. Return only the translated title:\n\n{blog_title}"
            )
        ]
        content_msg = [
            HumanMessage(
                translation_prompt.format(
                    current_language=state["current_language"],
                    blog_title=blog_title,
                    blog_content=blog_content,
                )
            )
        ]

        translated_title = self.llm.invoke(title_msg).content
        translated_content = self.llm.invoke(content_msg).content
        return {"blog": {"title": translated_title, "content": translated_content}}   


    
    def route(self, state:BlogState):
        return {"current_language": state["current_language"]}


    def route_decision(self, state:BlogState):
        """
        Route the content to the respective translation function.
        """
        if state["current_language"] == "hindi":
            return "hindi"
        elif state["current_language"] == "french":
            return "french"
        else:
            return state["current_language"]