"""
PDF Summarizer Application using LangChain
Supports multiple summarization strategies: stuff, map_reduce, and refine
"""

import os

from typing import Optional, List


from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.chains.summarize import load_summarize_chain
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq


class PDFSummarizer:
    """
    A class to summarize PDF documents using various LangChain strategies.
    """
    
    def __init__(
        self, 
        model_name: str = "llama-3.1-8b-instant",
        temperature: float = 0,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """
        Initialize the PDF Summarizer.
        
        Args:
            model_name: Groq model to use (default: mixtral-8x7b-32768)
            temperature: Temperature for generation (0-1)
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between chunks
        """
        self.llm = ChatGroq(
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("GROQ_API_KEY")
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
        
    def load_pdf(self, pdf_path: str) -> List:
        """
        Load and split PDF into documents.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of document chunks
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Load PDF
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
        
        # Split documents
        split_docs = self.text_splitter.split_documents(documents)
        
        print(f"Loaded {len(documents)} pages, split into {len(split_docs)} chunks")
        return split_docs
    
    def summarize_stuff(self, docs: List, custom_prompt: Optional[str] = None) -> str:
        """
        Summarize using 'stuff' method - all content at once.
        Best for small documents.
        
        Args:
            docs: List of document chunks
            custom_prompt: Optional custom prompt template
            
        Returns:
            Summary text
        """
        if custom_prompt:
            prompt = PromptTemplate(
                template=custom_prompt,
                input_variables=["text"]
            )
            chain = load_summarize_chain(
                self.llm,
                chain_type="stuff",
                prompt=prompt
            )
        else:
            chain = load_summarize_chain(
                self.llm,
                chain_type="stuff"
            )
        
        summary = chain.run(docs)
        return summary
    
    def summarize_map_reduce(
        self, 
        docs: List,
        map_prompt: Optional[str] = None,
        combine_prompt: Optional[str] = None
    ) -> str:
        """
        Summarize using 'map_reduce' method.
        Summarizes each chunk, then combines summaries.
        Best for large documents.
        
        Args:
            docs: List of document chunks
            map_prompt: Optional prompt for mapping step
            combine_prompt: Optional prompt for combining step
            
        Returns:
            Summary text
        """
        prompts = {}
        
        if map_prompt:
            prompts['map_prompt'] = PromptTemplate(
                template=map_prompt,
                input_variables=["text"]
            )
        
        if combine_prompt:
            prompts['combine_prompt'] = PromptTemplate(
                template=combine_prompt,
                input_variables=["text"]
            )
        
        chain = load_summarize_chain(
            self.llm,
            chain_type="map_reduce",
            **prompts
        )
        
        summary = chain.run(docs)
        return summary
    
    def summarize_refine(
        self,
        docs: List,
        question_prompt: Optional[str] = None,
        refine_prompt: Optional[str] = None
    ) -> str:
        """
        Summarize using 'refine' method.
        Iteratively refines summary with each chunk.
        Good for detailed, nuanced summaries.
        
        Args:
            docs: List of document chunks
            question_prompt: Optional initial prompt
            refine_prompt: Optional refine prompt
            
        Returns:
            Summary text
        """
        prompts = {}
        
        if question_prompt:
            prompts['question_prompt'] = PromptTemplate(
                template=question_prompt,
                input_variables=["text"]
            )
        
        if refine_prompt:
            prompts['refine_prompt'] = PromptTemplate(
                template=refine_prompt,
                input_variables=["existing_answer", "text"]
            )
        
        chain = load_summarize_chain(
            self.llm,
            chain_type="refine",
            **prompts
        )
        
        summary = chain.run(docs)
        return summary
    
    def summarize(
        self,
        pdf_path: str,
        method: str = "map_reduce",
        custom_prompts: Optional[dict] = None
    ) -> str:
        """
        Main method to summarize a PDF.
        
        Args:
            pdf_path: Path to PDF file
            method: Summarization method ('stuff', 'map_reduce', or 'refine')
            custom_prompts: Optional dictionary of custom prompts
            
        Returns:
            Summary text
        """
        # Load and split PDF
        docs = self.load_pdf(pdf_path)
        
        # Choose summarization method
        if method == "stuff":
            prompt = custom_prompts.get("stuff_prompt") if custom_prompts else None
            return self.summarize_stuff(docs, prompt)
        
        elif method == "map_reduce":
            map_prompt = custom_prompts.get("map_prompt") if custom_prompts else None
            combine_prompt = custom_prompts.get("combine_prompt") if custom_prompts else None
            return self.summarize_map_reduce(docs, map_prompt, combine_prompt)
        
        elif method == "refine":
            question_prompt = custom_prompts.get("question_prompt") if custom_prompts else None
            refine_prompt = custom_prompts.get("refine_prompt") if custom_prompts else None
            return self.summarize_refine(docs, question_prompt, refine_prompt)
        
        else:
            raise ValueError(f"Unknown method: {method}. Use 'stuff', 'map_reduce', or 'refine'")


