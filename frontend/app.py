import os

import requests
import streamlit as st

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

def call_api(endpoint, payload):
    """Send a POST request to the FastAPI backend."""

    try:
        response = requests.post(
            f"{API_BASE_URL}{endpoint}",
            json=payload,
            timeout=120,
        )

        result = response.json()

        if response.status_code == 200:
            return result

        st.error(result.get("message", "API request failed."))
        return None

    except requests.exceptions.RequestException as error:
        st.error(f"Unable to connect to the API: {error}")
        return None

st.set_page_config(
    page_title="AI Software Engineering Assistant",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 AI Software Engineering Assistant")

st.write(
    "An AI-powered assistant for repository analysis, "
    "Python code review, and automated test generation."
)

st.sidebar.title("Navigation")

st.sidebar.write(
    "Choose an operation to work with your Python repository."
)

st.sidebar.divider()

st.sidebar.subheader("About")

st.sidebar.write(
    "AI Software Engineering Assistant"
)

st.sidebar.caption(
    "Built with Streamlit, FastAPI, LangChain, and Gemini."
)

st.sidebar.divider()

st.sidebar.subheader("Backend Status")

try:
    health_response = requests.get(
        f"{API_BASE_URL}/health",
        timeout=5,
    )

    if health_response.status_code == 200:
        st.sidebar.success("Backend connected")
    else:
        st.sidebar.error("Backend unavailable")

except requests.exceptions.RequestException:
    st.sidebar.error("Backend unavailable")

page = st.sidebar.selectbox(
    "Select an operation",
    [
        "Repository Analysis",
        "Ask Questions",
        "Code Review",
        "Generate Tests",
    ],
)

st.subheader(page)

st.caption(
    "AI-powered tools to understand, review, and improve your Python codebase."
)

st.divider()

if page == "Repository Analysis":
    st.write("Load and index a Python repository.")

    repository_path = st.text_input(
        "Repository path",
        placeholder="C:/Users/DELL/Documents/my-python-project",
    )

    if st.button("Load Repository"):
        if repository_path:
            result = call_api(
                "/repository/load",
                {"repository_path": repository_path},
            )

            if result:
                st.success(result["message"])
                st.json(result["data"])
        else:
            st.warning("Please enter a repository path.")

elif page == "Ask Questions":
    st.write("Ask questions about your loaded Python repository.")

    question = st.text_area(
        "Enter your question",
        placeholder="What does this repository do?",
    )

    if st.button("Ask Question"):
        if question:
            with st.spinner("Generating answer..."):
                result = call_api(
                    "/repository/ask",
                    {"question": question},
            )

            if result:
                st.success("Answer generated successfully.")

                answer_data = result["data"].get("result", result["data"])
                answer = answer_data.get("answer", answer_data)

                st.markdown(answer)
        else:
            st.warning("Please enter a question.")

elif page == "Code Review":
    st.write("Review Python code using AI.")

    source_code = st.text_area(
        "Enter Python code",
        height=250,
        placeholder="def example():\n    return 42",
    )

    if st.button("Review Code"):
        if source_code:
            with st.spinner("Reviewing your code..."):
                result = call_api(
                    "/code/review",
                    {"source_code": source_code},
                )

            if result:
                st.success("Code review completed.")

                review_data = result["data"].get("result", result["data"])
                review = review_data.get("review", review_data)

                st.markdown(review)
        else:
            st.warning("Please enter Python code.")

elif page == "Generate Tests":
    st.write("Generate unit tests for your Python code.")

    source_code = st.text_area(
        "Enter Python code",
        height=250,
        placeholder="def add(a, b):\n    return a + b",
    )

    if st.button("Generate Tests"):
        if source_code:
            with st.spinner("Generating unit tests..."):
                result = call_api(
                    "/code/generate-tests",
                    {"source_code": source_code},
                )

            if result:
                st.success("Tests generated successfully.")

                test_data = result["data"].get("result", result["data"])
                test_code = test_data.get("test_code", test_data)

                st.code(test_code, language="python")
        else:
            st.warning("Please enter Python code.")