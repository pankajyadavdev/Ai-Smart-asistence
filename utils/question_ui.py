import streamlit as st
from utils.question_generator import generate_questions

def show_question_generator(question_type):

    col1, col2 = st.columns(2)

    with col1:
        num_questions = st.number_input(
            "Number of questions",
            min_value=1,
            max_value=50,
            value=5,
            step=1,
            key="qna_question_count"
        )

    with col2:
        difficulty = st.selectbox(
            "Difficulty",
            ["Easy", "Medium", "Hard"],
            index=1,
            key="qna_difficulty"
        )

    if st.button(
        "Generate Questions",
        type="primary",
        use_container_width=True
    ):

        chunks = st.session_state.get("chunks", [])

        if not chunks:
            st.warning("Please upload a PDF first.")
            return

        context = "\n\n".join(
            chunk["text"] for chunk in chunks
        )

        st.session_state.generated_questions = []

        try:
            with st.spinner("Generating questions..."):

                questions = generate_questions(
                    context=context,
                    num_questions=int(num_questions),
                    difficulty=difficulty,
                    question_type=question_type
                )

                st.session_state.generated_questions = questions

            if len(questions) < num_questions:
                st.warning(
                    f"Generated {len(questions)} of "
                    f"{num_questions} requested questions."
                )
            else:
                st.success(
                    f"{len(questions)} questions generated."
                )

        except Exception as e:
            st.error(f"Generation failed: {e}")

    questions = st.session_state.get(
        "generated_questions", []
    )

    for i, question in enumerate(questions, 1):

        with st.container(border=True):

            st.markdown(
                f"**Q{i}. {question['question']}**"
            )

            for j, option in enumerate(
                question.get("options", [])
            ):
                st.write(f"{chr(65 + j)}. {option}")

            with st.expander("Show Answer"):

                st.markdown(
                    f"**Answer:** {question['answer']}"
                )

                if question.get("explanation"):
                    st.write(question["explanation"])