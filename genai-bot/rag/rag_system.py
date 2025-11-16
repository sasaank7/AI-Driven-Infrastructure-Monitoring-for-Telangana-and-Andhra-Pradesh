"""
Retrieval-Augmented Generation (RAG) System
For GHMC/Municipal Policy Documents and Citizen Assistance
"""

import os
from typing import List, Dict, Optional
import logging
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chat_models import ChatOpenAI
from langchain.chains import RetrievalQA
from langchain.document_loaders import PyPDFLoader, TextLoader
from langchain.prompts import PromptTemplate

logger = logging.getLogger(__name__)

class InfrastructureRAG:
    """
    RAG system for infrastructure monitoring queries

    Features:
    - Load and index government policy documents
    - Answer questions about construction rules, pothole reporting
    - Multi-language support (English, Telugu, Urdu)
    - Context-aware responses
    """

    def __init__(
        self,
        documents_dir: str = "data/policy_documents",
        persist_dir: str = "data/vector_db",
        model_name: str = "gpt-4",
        temperature: float = 0.3
    ):
        """
        Initialize RAG system

        Args:
            documents_dir: Directory containing policy documents
            persist_dir: Directory to persist vector database
            model_name: OpenAI model to use
            temperature: Model temperature for generation
        """
        self.documents_dir = documents_dir
        self.persist_dir = persist_dir

        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings()

        # Initialize LLM
        self.llm = ChatOpenAI(
            model_name=model_name,
            temperature=temperature
        )

        # Initialize or load vector store
        self.vectorstore = self._load_or_create_vectorstore()

        # Create QA chain
        self.qa_chain = self._create_qa_chain()

        logger.info("RAG system initialized successfully")

    def _load_or_create_vectorstore(self):
        """Load existing vectorstore or create new one"""

        if os.path.exists(self.persist_dir):
            logger.info(f"Loading existing vector database from {self.persist_dir}")
            vectorstore = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings
            )
        else:
            logger.info("Creating new vector database")
            documents = self._load_documents()
            chunks = self._split_documents(documents)

            vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=self.persist_dir
            )
            vectorstore.persist()

        return vectorstore

    def _load_documents(self) -> List:
        """Load policy documents from directory"""

        documents = []

        if not os.path.exists(self.documents_dir):
            logger.warning(f"Documents directory not found: {self.documents_dir}")
            return documents

        for file_path in Path(self.documents_dir).glob("**/*"):
            if file_path.suffix == ".pdf":
                loader = PyPDFLoader(str(file_path))
                documents.extend(loader.load())
            elif file_path.suffix == ".txt":
                loader = TextLoader(str(file_path))
                documents.extend(loader.load())

        logger.info(f"Loaded {len(documents)} documents")
        return documents

    def _split_documents(self, documents: List) -> List:
        """Split documents into chunks"""

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

        chunks = text_splitter.split_documents(documents)
        logger.info(f"Split into {len(chunks)} chunks")

        return chunks

    def _create_qa_chain(self):
        """Create question-answering chain"""

        # Custom prompt template
        template = """You are a helpful assistant for the AI Infrastructure Monitoring System serving Telangana and Andhra Pradesh.

You help citizens and municipal officers with:
1. Reporting potholes and construction violations
2. Understanding GHMC/municipal rules and policies
3. Checking complaint status
4. Learning about infrastructure regulations

Use the following pieces of context to answer the question. If you don't know the answer based on the context, say so clearly.

Context: {context}

Question: {question}

Answer in a clear, helpful manner. If the question is in Telugu or Urdu, respond in the same language.

Answer:"""

        PROMPT = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )

        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 4}),
            return_source_documents=True,
            chain_type_kwargs={"prompt": PROMPT}
        )

        return qa_chain

    def query(self, question: str, language: str = "en") -> Dict:
        """
        Query the RAG system

        Args:
            question: User's question
            language: Language code (en, te, ur)

        Returns:
            Answer with sources
        """
        try:
            # Translate question if needed
            if language != "en":
                question = self._translate_to_english(question, language)

            # Get answer
            result = self.qa_chain({"query": question})

            answer = result["result"]
            sources = result.get("source_documents", [])

            # Translate answer back if needed
            if language != "en":
                answer = self._translate_from_english(answer, language)

            return {
                "answer": answer,
                "sources": [
                    {
                        "content": doc.page_content[:200],
                        "metadata": doc.metadata
                    }
                    for doc in sources
                ],
                "confidence": "high" if sources else "low"
            }

        except Exception as e:
            logger.error(f"Error querying RAG: {e}")
            return {
                "answer": "I apologize, but I encountered an error processing your question. Please try again.",
                "sources": [],
                "confidence": "error"
            }

    def add_document(self, document_path: str):
        """
        Add new document to the knowledge base

        Args:
            document_path: Path to document to add
        """
        try:
            if document_path.endswith(".pdf"):
                loader = PyPDFLoader(document_path)
            elif document_path.endswith(".txt"):
                loader = TextLoader(document_path)
            else:
                raise ValueError("Unsupported file format")

            documents = loader.load()
            chunks = self._split_documents(documents)

            # Add to vectorstore
            self.vectorstore.add_documents(chunks)
            self.vectorstore.persist()

            logger.info(f"Added document: {document_path}")

        except Exception as e:
            logger.error(f"Error adding document: {e}")
            raise

    def _translate_to_english(self, text: str, from_language: str) -> str:
        """Translate text to English (placeholder)"""
        # TODO: Implement actual translation using Google Translate API or similar
        # For now, return as is
        return text

    def _translate_from_english(self, text: str, to_language: str) -> str:
        """Translate text from English (placeholder)"""
        # TODO: Implement actual translation
        return text

class CitizenAssistant:
    """
    Citizen-facing chatbot assistant
    """

    def __init__(self, rag_system: InfrastructureRAG):
        """
        Initialize citizen assistant

        Args:
            rag_system: RAG system instance
        """
        self.rag = rag_system
        self.conversation_history = {}

    def handle_message(
        self,
        user_id: str,
        message: str,
        language: str = "en"
    ) -> Dict:
        """
        Handle incoming message from citizen

        Args:
            user_id: Unique user identifier
            message: User's message
            language: Language code

        Returns:
            Bot response
        """

        # Classify intent
        intent = self._classify_intent(message)

        if intent == "pothole_report":
            return self._handle_pothole_report_query(message, language)
        elif intent == "construction_query":
            return self._handle_construction_query(message, language)
        elif intent == "status_check":
            return self._handle_status_check(message, language)
        elif intent == "policy_question":
            return self._handle_policy_question(message, language)
        else:
            return self._handle_general_query(message, language)

    def _classify_intent(self, message: str) -> str:
        """Classify user intent from message"""

        message_lower = message.lower()

        # Simple keyword-based classification
        if any(word in message_lower for word in ["pothole", "road", "crack", "damage"]):
            return "pothole_report"
        elif any(word in message_lower for word in ["construction", "building", "illegal", "permit"]):
            return "construction_query"
        elif any(word in message_lower for word in ["status", "complaint", "check", "track"]):
            return "status_check"
        elif any(word in message_lower for word in ["rule", "law", "regulation", "policy"]):
            return "policy_question"
        else:
            return "general"

    def _handle_pothole_report_query(self, message: str, language: str) -> Dict:
        """Handle pothole reporting queries"""

        response = {
            "intent": "pothole_report",
            "message": """To report a pothole:

1. Take a clear photo of the pothole
2. Note the location (address or nearby landmark)
3. Submit through:
   - Mobile app
   - WhatsApp: Send to +91-XXXX-XXXXXX
   - Web portal: https://infra.telangana.gov.in

Your complaint will be registered with a tracking ID.
You'll receive updates via SMS.

Would you like me to guide you through the submission process?""",
            "actions": [
                {"type": "button", "label": "Submit Now", "action": "open_form"},
                {"type": "button", "label": "Learn More", "action": "more_info"}
            ]
        }

        return response

    def _handle_construction_query(self, message: str, language: str) -> Dict:
        """Handle construction-related queries"""

        # Use RAG for detailed policy information
        rag_response = self.rag.query(message, language)

        return {
            "intent": "construction_query",
            "message": rag_response["answer"],
            "sources": rag_response["sources"],
            "actions": [
                {"type": "button", "label": "Check Building Permit", "action": "check_permit"},
                {"type": "button", "label": "Report Violation", "action": "report_violation"}
            ]
        }

    def _handle_status_check(self, message: str, language: str) -> Dict:
        """Handle complaint status check"""

        return {
            "intent": "status_check",
            "message": "Please provide your complaint ID to check status.\n\nFormat: POT-XXXXX or CON-XXXXX",
            "requires_input": True,
            "input_type": "complaint_id"
        }

    def _handle_policy_question(self, message: str, language: str) -> Dict:
        """Handle policy questions using RAG"""

        rag_response = self.rag.query(message, language)

        return {
            "intent": "policy_question",
            "message": rag_response["answer"],
            "sources": rag_response["sources"],
            "confidence": rag_response["confidence"]
        }

    def _handle_general_query(self, message: str, language: str) -> Dict:
        """Handle general queries"""

        rag_response = self.rag.query(message, language)

        return {
            "intent": "general",
            "message": rag_response["answer"],
            "sources": rag_response.get("sources", [])
        }

# Sample policy documents content (to be saved in data/policy_documents/)
SAMPLE_POLICY_CONTENT = {
    "ghmc_pothole_reporting.txt": """
GHMC Pothole Reporting Guidelines

1. Reporting Channels:
   - GHMC Mobile App
   - Website: https://ghmc.gov.in
   - WhatsApp: +91-040-21111111
   - Toll-free: 155304

2. Information Required:
   - Photo of pothole
   - Location (address/GPS)
   - Approximate size
   - Contact details

3. Response Time:
   - Minor potholes: 48 hours
   - Major potholes: 24 hours
   - Severe cases: Immediate action

4. Complaint Tracking:
   - Unique ID provided
   - SMS updates
   - Online status check
""",

    "building_permission_rules.txt": """
GHMC Building Permission Rules - Hyderabad

1. When Permission Required:
   - New construction
   - Addition of floors
   - Structural changes
   - Commercial conversion

2. Documents Needed:
   - Site plan
   - Building plan
   - Structural drawings
   - Title deed

3. Approval Process:
   - Submit application online
   - Technical scrutiny: 7 days
   - Field inspection: 3 days
   - Final approval: 30 days

4. Penalties for Violations:
   - Unauthorized construction: Fine + Demolition
   - Extra floors: Rs. 10,000 per floor
   - No permit: Rs. 50,000 + stop work notice

5. Regularization:
   - Building Regularization Scheme (BRS)
   - Applicable for specific violations
   - Check eligibility online
"""
}
