# import os
# import google.generativeai as genai
# import chromadb
# from chromadb.utils import embedding_functions
# from pypdf import PdfReader
# import io

# class RAGSystem:
#     def __init__(self, api_key):
#         if not api_key:
#             raise ValueError("Google API Key is required")

     
#         self.model = genai.GenerativeModel("models/gemini-flash-latest")
#         self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
#         self.collection = self.chroma_client.get_or_create_collection(
#             name="documents"
#         )

#     def ingest_pdf(self, file_content, filename):
#         existing = self.collection.get(where={"source": filename})

#         if existing["ids"]:
#             print("Document already indexed. Skipping...")
#             return 0
#         reader = PdfReader(io.BytesIO(file_content))
#         text = ""

#         for page in reader.pages:
#             extracted = page.extract_text()
#             if extracted:
#                 text += extracted + "\n"

#         chunk_size = 1000
#         chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

#         documents, ids, metadatas, embeddings = [], [], [], []

#         for i, chunk in enumerate(chunks):
#             try:
#                 emb_result = genai.embed_content(
#                     model="models/text-embedding-004",
#                     content=chunk
#                 )

#                 documents.append(chunk)
#                 embeddings.append(emb_result["embedding"])
#                 ids.append(f"{filename}_{i}")
#                 metadatas.append({
#                     "source": filename,
#                     "chunk_index": i
#                 })

#             except Exception as e:
#                 print(f"Embedding failed for chunk {i}: {e}")

#         if documents:
#             self.collection.add(
#                 documents=documents,
#                 embeddings=embeddings,
#                 ids=ids,
#                 metadatas=metadatas
#             )

#         return len(chunks)

#     def query(self, query_text):
#         print("Querying RAG system...query_text",query_text)
#         greetings = ["hi", "hello", "hey", "assalam u alaikum"]
        
#         if query_text.lower() in greetings:
#             return "Hello! How can I help you today?"

#         # if self.collection.count() == 0:
#         #     print("No documents uploaded yet.")
#         #     return "No documents uploaded yet."
       
#         try:
#             emb_result = genai.embed_content(
#                 model="models/gemini-embedding-001",
#                 content=query_text
#             )
#             print("Embedding success")
#         except Exception as e:
#             print("Embedding error:", e)
#             return "Embedding failed."

#         print("Querying RAG system...emb_result",emb_result)

#         results = self.collection.query(
#             query_embeddings=[emb_result["embedding"]],
#             n_results=3
#         )
#         print(results)

#         import re
#         def clean_text(text):
#             text = re.sub(r'\s+', ' ', text)
#             text = text.replace("●", "-")
#             return text.strip()

#         context_text = "\n\n".join(results["documents"][0])
#         context_text = clean_text(context_text)[:2000]

#         prompt = f"""
#         You are a helpful, polite assistant.

#         Behavior rules:
#         1. If the user's message is a greeting (e.g., "hi", "hello", "hey", "assalam u alaikum"),
#         respond with a friendly greeting only. Do NOT use the context.
#         2. If the message is a question:
#         - Answer strictly using the provided context.
#         - Do NOT add external knowledge.
#         - Do NOT guess or assume.
#         3. If the answer cannot be found in the context, reply exactly with:
#         "Not in context."

#         Context:
#         {context_text}

#         User message:
#         {query_text}

#         Assistant response:
#         """

#         print("Querying RAG system...Prompy",prompt)
#         try:
#             response = self.model.generate_content(
#                 prompt,
#                 generation_config={
#                     "temperature": 0.2,
#                     "max_output_tokens": 512
#                 }
#             )
#             print(response.text)
#             return response.text
#         except Exception as e:
#             print("Gemini error:", e)
#             return "LLM generation failed."


















import os
from dotenv import load_dotenv

# Document loader & text splitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Google Generative AI LLM & Embeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from langchain_chroma import Chroma

# Prompt templates
from langchain_core.prompts import ChatPromptTemplate

# LCEL pipeline component
from langchain_core.runnables import RunnablePassthrough


# Load environment variables from .env
load_dotenv()

class RAGSystem:
    """
    RAG (Retrieval-Augmented Generation) System
    - Loads PDFs, splits them, and stores embeddings in Chroma
    - Answers queries using Google Gemini model
    """

    def __init__(self, api_key: str):
        # Ensure API key is provided
        if not api_key:
            raise ValueError("Google API Key is required")
        
        os.environ["GOOGLE_API_KEY"] = api_key

            # 1. Initialize with the only available embedding model in your list
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-001"
        )

        # 2. Vector Store (Note: If you change models, delete your old /chroma_db folder!)
        self.vector_store = Chroma(
            collection_name="documents",
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )

        # 3. Use the powerful new Gemini 3 Flash for the LLM
        self.llm = ChatGoogleGenerativeAI(
            model="models/gemini-3-flash-preview", 
            temperature=0.3,
            max_tokens=1000
        )
        # Define system prompt for RAG answers
        system_prompt = (
            "You are an assistant for question-answering tasks. "
            "Use the following pieces of retrieved context to answer "
            "the question. If you don't know the answer, say that you "
            "don't know. Use three sentences maximum and keep the "
            "answer concise.\n\n"
            "{context}"
        )

        # Create a ChatPromptTemplate
        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                ("human", "{input}"),
            ]
        )

    def ingest_pdf(self, file_path: str) -> int:
        """
        Load a PDF, split it into chunks, and store embeddings in ChromaDB.
        Returns the number of chunks ingested.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            # Load PDF
            loader = PyPDFLoader(file_path)
            docs = loader.load()

            # Split text into manageable chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,     # Number of characters per chunk
                chunk_overlap=200    # Overlap between chunks
            )
            splits = text_splitter.split_documents(docs)

            # Add documents to vector store
            if splits:
                self.vector_store.add_documents(documents=splits)

            return len(splits)

        except Exception as e:
            print(f"Error ingesting PDF: {e}")
            raise e
    def query(self, query_text: str) -> str:
        # 1. Greeting Check
        greetings = ["hi", "hello", "hey", "assalam u alaikum"]
        if query_text.lower().strip() in greetings:
            return "Hello! How can I help you today?"

        # 2. Advanced Retrieval using MMR
        # fetch_k=20 looks at more candidates, k=6 ensures we get enough context 
        # to cover the full resume.
        docs = self.vector_store.search(
            query=query_text,
            search_type="mmr",
            k=6, 
            fetch_k=20
        )
        
        if not docs:
            return "No relevant information found in the documents."

        # 3. Format Context clearly for the LLM
        context_str = "\n\n---\n\n".join([doc.page_content for doc in docs])
        print("context_str",context_str)

        # 4. Use the predefined prompt template
        # We invoke the chain or format the prompt manually
        messages = self.prompt.format_messages(
            context=context_str,
            input=query_text
        )

        try:
            # 5. Get response from Gemini
            llm_result = self.llm.invoke(messages)
            
            # Gemini's content can be a string or a list of parts
            if hasattr(llm_result, 'content'):
                # If it's the standard LangChain format
                if isinstance(llm_result.content, str):
                    return llm_result.content
                # If it's a list of dicts (sometimes seen in multimodal)
                return "".join([part['text'] for part in llm_result.content if 'text' in part])
            
            return str(llm_result)

        except Exception as e:
            print(f"Detailed Error: {str(e)}")
            return "Sorry, I encountered an error processing your request."