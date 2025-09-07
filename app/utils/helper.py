import logging
import asyncio
import os
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from langchain_core.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
)
from typing_extensions import  TypedDict
from .com_utils import llm
from langchain.memory import ConversationBufferMemory
from jobs.models import State
# Initialize memory globally
memory = ConversationBufferMemory(return_messages=True)

class State(TypedDict):
    question: str
    query: str
    result: str
    answer: str
    
class TextExtractionService:
    """A service to convert PDF documents to images asynchronously."""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    async def convert_pdf_to_image(self, pdf_path: str, output_folder: str = "pdf_images"):
        """
        Convert a PDF into images asynchronously.

        Args:
            pdf_path (str): Path to input PDF
            output_folder (str): Folder to save output images

        Returns:
            dict: Conversion result with saved image paths
        """
        poppler_path = "poppler-25.07.0/Library/bin"  # fix your actual path

        # Run the blocking conversion in a separate thread
        images = await asyncio.to_thread(
            convert_from_path, pdf_path, poppler_path=poppler_path
        )

        os.makedirs(output_folder, exist_ok=True)
        self.logger.info("Folder created successfully")

        # Run all saves concurrently (no need for .append)
        await asyncio.gather(*[
            asyncio.to_thread(
                img.save, os.path.join(output_folder, f"{i+1}_page.png"), "PNG"
            )
            for i, img in enumerate(images)
        ])

        self.logger.info("Images saved successfully")
        return {"results": "pdf converted to images successfully"}

        
    async def extract_text_from_image_1(self, folder_path: str = 'pdf_images'):
        """
        Extract text from images in sequence (1_page.png, 2_page.png, ...).
        """
        pytesseract.pytesseract.tesseract_cmd = "C:/Program Files/Tesseract-OCR/tesseract.exe"

        results = []

        # Get files in numeric order
        image_files = sorted(
            [f for f in os.listdir(folder_path) if f.endswith('.png')],
            key=lambda x: int(x.split("_")[0])
        )

        for image_file in image_files:
            image_path = os.path.join(folder_path, image_file)

            # Run OCR in background thread (non-blocking for event loop)
            text = await asyncio.to_thread(
                pytesseract.image_to_string, Image.open(image_path)
            )

            self.logger.info("Text extracted successfully")
            results.append(text)

        return results




class SqlRagAgent:
    """Agent to decide between SQL query or vector DB retrieval and generate final answers."""

    async def make_decision(state: State) -> str:
        """
        Decide which retrieval method to use: SQL query or vector database.

        Args:
            state (State): The current state containing retrieval info.

        Returns:
            str: The chosen retrieval method.
        """
        print("--> decision node:", state["query"]["retrival"])
        return state["query"]["retrival"]

    async def final_answer(state: State):
        """
        Generate the final answer using the chat LLM asynchronously.

        Args:
            state (State): Current state containing question and retrieved context.
            memory: Chat memory object.

        Returns:
            dict: Dictionary with 'answer' and updated 'memory'.
        """
        print("--> final answer")

        chat_history = memory.chat_memory.messages

        chat_template = ChatPromptTemplate.from_messages(
            [
                HumanMessagePromptTemplate.from_template(
                    "From the given data, answer the user query."
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                HumanMessagePromptTemplate.from_template(
                    "context: {context}. question: {question}"
                ),
            ]
        )

        # Build chain
        chain = chat_template | llm

        # Run blocking invoke in background thread
        answer = await asyncio.to_thread(
            chain.invoke,
            {
                "question": state["question"],
                "context": state["result"],
                "chat_history": chat_history,
            }
        )

        # Update chat memory
        memory.chat_memory.add_user_message(state["question"])
        memory.chat_memory.add_ai_message(answer.content)

        return {"answer": answer, "memory": memory}
