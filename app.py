
import pandas as pd
import streamlit as st

from agent import run_agent

st.set_page_config(
    page_title="AI SQL Self-Correcting Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("AI SQL Query Generator & Self-Correcting Agent")

st.write(
    "Ask questions about company data in natural language. "
    "The AI agent generates SQL, executes it, reflects on errors, "
    "and attempts to correct its own queries."
)

st.divider()

demo_mode = st.checkbox(
    "Enable Self-Correction Mode",
    value=False,
    help=(
        "When enabled, the agent deliberately introduces "
        "an incorrect table name to demonstrate reflection "
        "and self-correction."
    )
)

# if demo_mode:
#     st.warning(
#         "Self-Correction Mode enabled: An intentional SQL error "
#         "will be introduced to demonstrate self-correction."
#     )
# else:
#     st.info(
#         "Normal mode: The agent will generate and execute "
#         "SQL without deliberately introducing errors."
#     )

user_question = st.text_area(
    "Ask your question",
    placeholder="Example: Show me all employees working in Engineering",
    height=100
)


if st.button("Generate SQL & Execute", type="primary"):

    if not user_question.strip():

        st.warning("Please enter a question.")

    else:

        with st.spinner("AI Agent is processing your question..."):

            try:

                result = run_agent(
                    user_question,
                    demo_mode=demo_mode
                )

                st.subheader("Agent Execution Journey")

                for attempt in result["attempt_history"]:

                    attempt_number = attempt["attempt"]

                    if attempt["success"]:
                        status = "Successful"
                        icon = "✅"
                    else:
                        status = "Failed"
                        icon = "❌"

                    with st.expander(
                        f"{icon} Attempt {attempt_number} - {status}",
                        expanded=True
                    ):

                        st.markdown("**Generated SQL**")

                        st.code(
                            attempt["sql"],
                            language="sql"
                        )

                        if attempt["success"]:

                            st.success(
                                "SQL executed successfully."
                            )

                        else:

                            st.error(
                                f"Execution Error: {attempt['error']}"
                            )

                        if "corrected_sql" in attempt:

                            st.markdown(
                                "**Reflection: Corrected SQL**"
                            )

                            st.code(
                                attempt["corrected_sql"],
                                language="sql"
                            )

                st.divider()

                if result.get("unsupported", False):

                    st.warning(
                        "The requested information is not available "
                        "in the current database schema."
                    )

                    st.info(
                        "Please ask a question related to the "
                        "available employee and department data."
                    )

                elif result["success"]:

                    st.success(
                        "Agent successfully generated and executed SQL!"
                    )

                    st.subheader("Final Generated SQL")

                    st.code(
                        result["sql"],
                        language="sql"
                    )

                    st.subheader("Query Results")

                    if result["data"]:

                        dataframe = pd.DataFrame(
                            result["data"],
                            columns=result["columns"]
                        )

                        st.dataframe(
                            dataframe,
                            use_container_width=True
                        )

                        st.success(
                            f"Found {len(result['data'])} record(s)."
                        )

                    else:

                        st.info(
                            "No employees found matching your criteria. "
                            "The SQL query executed successfully."
                        )

                    st.info(
                        f"Total execution attempts: {result['attempts']}"
                    )

                else:

                    st.error(
                        "Agent could not generate a working SQL query."
                    )

                    if result["sql"]:

                        st.subheader("Last Generated SQL")

                        st.code(
                            result["sql"],
                            language="sql"
                        )

                    st.error(
                        f"Final Error: {result['error']}"
                    )

                    st.warning(
                        f"Total execution attempts: {result['attempts']}"
                    )

            except Exception as error:

                st.exception(error)
