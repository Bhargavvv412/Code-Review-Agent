import streamlit as st
import google.generativeai as genai

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Code Review Agent",
    page_icon="🤖",
    layout="wide"
)

# --- Gemini API Configuration ---
with st.sidebar:
    st.title("🔑 API Configuration")
    st.markdown("Get your free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).")
    
    # Use session state to store the API key securely
    if 'api_key' not in st.session_state:
        st.session_state.api_key = ''

    api_key_input = st.text_input(
        "Enter your Gemini API Key:", 
        type="password", 
        value=st.session_state.api_key,
        key="api_key_input_widget",
        on_change=lambda: st.session_state.update(api_key=st.session_state.api_key_input_widget)
    )
    
    if st.session_state.api_key:
        st.success("API Key configured!", icon="✅")
    else:
        st.warning("Please enter your API Key to begin.", icon="⚠️")

# --- AI Review Function ---
def get_gemini_review(api_key, code, language, review_types):
    """
    Calls the Gemini API to get a code review.
    
    Args:
        api_key (str): The user's Gemini API key.
        code (str): The code snippet to review.
        language (str): The programming language of the code.
        review_types (list): A list of review aspects to focus on.

    Returns:
        str: The formatted review from the AI, or None if an error occurs.
    """
    if not api_key:
        st.error("API Key is not configured. Please enter it in the sidebar.")
        return None

    try:
        genai.configure(api_key=api_key)
        
        # This is the "Industry Approach": A strong system prompt (persona)
        # and a dynamic user prompt based on selected options.
        
        system_prompt = """
        You are an expert AI-powered Code Review Agent. Your persona is that of a "Senior Principal Engineer" - helpful, insightful, precise, and focused on building high-quality, maintainable code. 
        
        You are reviewing a code snippet submitted by a developer.
        
        - Be constructive and provide clear, actionable feedback.
        - For bug fixes or optimizations, provide the corrected code snippet.
        - Use Markdown for all formatting.
        - Be encouraging but professional.
        """
        
        # --- Prompt Engineering: Dynamic User Prompt ---
        prompt_parts = [f"Here is a {language} code snippet to review:\n\n```\n{code}\n```\n"]
        prompt_parts.append("Please provide the following types of feedback, clearly separated by Markdown headings:")

        # This dictionary maps the user's selection to a specific instruction for the AI.
        review_instructions = {
            "Bug & Error Detection": "### 🐞 Bugs & Logical Errors\nAnalyze the code for potential bugs, runtime errors, logical fallacies, off-by-one errors, or unhandled exceptions. Provide corrected code snippets.",
            "Performance Optimization": "### ⚡ Performance Optimization\nIdentify any performance bottlenecks. Suggest optimizations, such as more efficient algorithms, data structures, or avoiding unnecessary computations.",
            "Style Guide & Best Practices": f"### 🎨 Style Guide & Best Practices\nReview the code for adherence to common {language} best practices and style guides (e.g., PEP 8 for Python, standard Java conventions). Comment on variable naming, function length, and readability.",
            "Documentation & Docstring Generation": "### 📚 Documentation & Comments\nGenerate clear, concise docstrings (e.g., Google-style for Python, JSDoc for JavaScript) for the main functions. Add inline comments for any complex or non-obvious logic."
        }
        
        for r_type in review_types:
            if r_type in review_instructions:
                prompt_parts.append(review_instructions[r_type])
        
        final_prompt = "\n\n".join(prompt_parts)

        # Initialize the model with the system prompt
        # We use the latest gemini-2.5-flash model
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash-preview-09-2025',
            system_instruction=system_prompt
        )
        
        # Generate the content
        response = model.generate_content(final_prompt)
        
        return response.text

    except Exception as e:
        st.error(f"An error occurred during the API call: {e}")
        return None

# --- Main Application UI ---
st.title("🤖 AI-Powered Code Review Agent")
st.markdown("Submit your code and select the review types you want. The AI agent will act as a Senior Engineer to give you feedback.")

# --- Input Controls ---
language = st.selectbox(
    "Select Code Language",
    ["Python", "JavaScript", "Java", "C++", "C#", "SQL", "Go", "TypeScript", "Other"]
)

review_types = st.multiselect(
    "Select Review Type(s)",
    ["Bug & Error Detection", "Performance Optimization", "Style Guide & Best Practices", "Documentation & Docstring Generation"],
    default=["Bug & Error Detection", "Style Guide & Best Practices"]
)

# --- Layout: Code Input vs. Review Output ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Your Code")
    code_input = st.text_area(
        "Paste your code snippet here:",
        height=500,
        placeholder="def my_function(a, b):\n    # ...\n    return a + b"
    )

analyze_button = st.button("🚀 Run AI Review", type="primary", use_container_width=True, disabled=not st.session_state.api_key)

with col2:
    st.subheader("AI Review")
    
    if analyze_button:
        if not code_input.strip():
            st.warning("Please paste some code to review.", icon="📋")
        elif not review_types:
            st.warning("Please select at least one review type.", icon="✅")
        else:
            with st.spinner("Senior Engineer is reviewing your code..."):
                review_result = get_gemini_review(
                    st.session_state.api_key,
                    code_input,
                    language,
                    review_types
                )
                
            if review_result:
                st.markdown(review_result)
            else:
                st.error("The review could not be completed.")
