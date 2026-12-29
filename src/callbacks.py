"""
8.5 Callback & Streaming Module

Provides real-time response streaming and agent reasoning visibility
inside Streamlit using LangChain's StreamlitCallbackHandler.
"""

from langchain_community.callbacks.streamlit import StreamlitCallbackHandler
from streamlit.delta_generator import DeltaGenerator


def create_streamlit_callback(container: DeltaGenerator) -> StreamlitCallbackHandler:
    """Create a StreamlitCallbackHandler bound to the given UI container."""
    return StreamlitCallbackHandler(
        parent_container=container,
        expand_new_thoughts=False,
    )
