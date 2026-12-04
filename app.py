
"""ReqBridge application entry point."""

import streamlit as st

from reqbridge.core.config import settings
from reqbridge.core.logger import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


def main() -> None:
    """Initialize and run the ReqBridge interface."""

    st.set_page_config(
        page_title=settings.app_name,
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    logger.info("ReqBridge application started")

    st.title("ReqBridge")
    st.subheader("AI-Powered Requirements Engineering Assistant")

    st.write(
        "Transform client discussions into clear, "
        "structured software requirements."
    )

    st.divider()

    st.info(
        "Welcome to ReqBridge. Your requirements "
        "engineering workspace is being prepared."
    )


if __name__ == "__main__":
    main()
