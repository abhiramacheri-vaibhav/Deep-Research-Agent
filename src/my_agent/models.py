import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama

load_dotenv()


def get_fast_model():
    return ChatGoogleGenerativeAI(
        model=os.environ["FAST_MODEL"],
        google_api_key=os.environ["GEMINI_API_KEY"],
    )


def get_writer_model():
    return ChatGoogleGenerativeAI(
        model=os.environ["LLM_MODEL"],
        google_api_key=os.environ["GEMINI_API_KEY"],
    )


def get_local_model():
    return ChatOllama(
        model=os.getenv("LOCAL_MODEL", "llama3.2:latest"),
        temperature=0,
    )