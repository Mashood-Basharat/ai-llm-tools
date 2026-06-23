from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.llms.openrouter import OpenRouter
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.agent.workflow import ReActAgent
from llama_index.core.workflow import Context
from llama_index.core.tools import QueryEngineTool
from llama_index.core.agent.workflow import AgentStream
import time
import nest_asyncio
import asyncio
from dotenv import load_dotenv
import os

nest_asyncio.apply()
load_dotenv()

class DocsAgent:
    _instance = None
   
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
   
    def __init__(self):
        if hasattr(self, "initialized"):
            return
       
        Settings.embed_model = OllamaEmbedding(model_name="all-minilm:22m")
        Settings.llm = OpenRouter(
            api_key=os.getenv("OPEN_ROUTER_KEY"),
            model="meta-llama/llama-3.2-3b-instruct:free",
            request_timeout=60 * 5
        )
        Settings.node_parser = SentenceSplitter(
            chunk_size=200,
            chunk_overlap=20
        )
       
        documents = SimpleDirectoryReader("docs").load_data(show_progress=True)
        index = VectorStoreIndex.from_documents(documents, show_progress=True)
        self.query_engine = index.as_query_engine()
       
        docs_query_tool = QueryEngineTool.from_defaults(
            self.query_engine,
            name="docs_query_tool",
            description="A RAG engine for docs. Use a detailed plain text question as input to the tool."
        )
       
        system_prompt =  """You are an AI assistant that answers questions using ONLY the docs_query_tool.

        CRITICAL RULES:
        1. ALWAYS use docs_query_tool - never use prior knowledge
        2. If information is not in the retrieved docs, respond: "I cannot find this information in the provided documentation."
        3. Focus ONLY on content directly related to the user's question
        4. Ignore irrelevant content about technology, health, education or anything related unless specifically asked
        5. For business models, extract exact names from the docs
        """

       
        self.agent = ReActAgent(
            tools=[docs_query_tool],
            llm=Settings.llm,
            system_prompt=system_prompt,
            verbose=False
        )
       
        self.ctx = Context(self.agent)
        print("Agent initialized with OpenRouter API.")
        self.initialized = True
   
    async def query_async(self, question):
        start = time.time()
        try:
            handler = self.agent.run(question, ctx=self.ctx)
           
            # Collect full stream
            buffer = ""
            async for ev in handler.stream_events():
                if isinstance(ev, AgentStream):
                    buffer += ev.delta
           
            # Wait for final result
            await handler

            # Extract text after last Answer:
            if "Answer:" in buffer:
                final_response = buffer.rsplit("Answer:", 1)[-1].strip()
            else:
                final_response = buffer.strip()

            print(f"\n\nResponse time: {time.time() - start:.2f}s")
            return final_response or "I cannot find this information in the provided documentation."
       
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
            return "I cannot find this information in the docs provided."
   
    def query(self, question):
        return asyncio.run(self.query_async(question))

if __name__ == "__main__":
    agent = DocsAgent()
    print(agent.query("How many documents are there that make complete documentation of course building for cvzone?"))
