import logging
from langchain_groq import ChatGroq
from app.config import settings

# Configure specialized AI execution logging channel
logger = logging.getLogger("groq_client")


def get_llm(temperature: float = 0.0) -> ChatGroq:
    """
    Factory function to initialize and configure the Groq LLM client wrapper.
    Utilizes the gemma2-9b-it model as the core reasoning engine.
    
    Args:
        temperature (float): Controls randomness. Default is 0.0 to ensure 
                             deterministic, highly stable JSON entity extraction.
                             
    Returns:
        ChatGroq: Configured LangChain compatible Groq client instance.
    """
    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("gsk_your_actual"):
        logger.critical("Invalid or unpopulated GROQ_API_KEY detected in the environment config.")
        raise ValueError("GROQ_API_KEY is not properly set up in the .env file.")

    try:
        # Initialize the LangChain-Groq client using variables from config.py
        llm = ChatGroq(
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL_NAME,
            temperature=temperature,
            max_tokens=None,     # Allow the model to dynamically scale response parsing limits
            timeout=30,          # Set execution bounds to prevent request hanging
            max_retries=2,       # Resilient retry logic for handle transient connection drops
        )
        logger.info(f"Groq Client initialized successfully with model: {settings.GROQ_MODEL_NAME}")
        return llm
        
    except Exception as e:
        logger.error(f"Failed to instantiate ChatGroq engine wrapper: {str(e)}")
        raise e