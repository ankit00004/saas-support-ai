
import streamlit as st
import httpx

API_URL = "http://127.0.0.1:8000"


# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="FlowPilot AI Support",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 FlowPilot AI Customer Support")
st.caption("Your intelligent SaaS support assistant")


# ==================================
# SESSION STATE
# ==================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ==================================
# SIDEBAR
# ==================================

st.sidebar.title("FlowPilot")

page = st.sidebar.radio(
    "Navigation",
    ["AI Chat", "Create Ticket", "Ticket Dashboard"]
)

st.sidebar.divider()

st.sidebar.subheader("Conversation")

if st.session_state.conversation_id:

    st.sidebar.caption("Current Conversation ID")

    st.sidebar.code(
        st.session_state.conversation_id
    )

if st.sidebar.button("New Conversation"):

    st.session_state.messages = []
    st.session_state.conversation_id = None
    st.session_state.pending_question = None

    st.rerun()


# Resume an existing conversation
with st.sidebar.expander("Resume Previous Chat"):

    resume_id = st.text_input(
        "Enter Conversation ID"
    )

    if st.button("Load Conversation"):

        if not resume_id.strip():

            st.warning("Please enter a conversation ID.")

        else:

            try:

                response = httpx.get(
                    f"{API_URL}/conversations/{resume_id.strip()}",
                    timeout=30
                )

                response.raise_for_status()

                result = response.json()

                st.session_state.conversation_id = (
                    result["conversation_id"]
                )

                st.session_state.messages = (
                    result["messages"]
                )

                st.session_state.pending_question = None

                st.success("Conversation restored!")

                st.rerun()

            except httpx.HTTPError as error:

                st.error(f"Unable to load conversation: {error}")


# ==================================
# AI CHAT
# ==================================

if page == "AI Chat":

    st.header("Chat with AI Support")

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


    # Customer question
    if st.session_state.pending_question is None:

        question = st.chat_input(
            "Ask anything about FlowPilot..."
        )

        if question:

            with st.spinner("FlowPilot AI is thinking..."):

                try:

                    payload = {
                        "question": question
                    }

                    if st.session_state.conversation_id:

                        payload["conversation_id"] = (
                            st.session_state.conversation_id
                        )

                    response = httpx.post(
                        f"{API_URL}/chat",
                        json=payload,
                        timeout=90
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.session_state.conversation_id = (
                        result["conversation_id"]
                    )

                    st.session_state.messages.append({
                        "role": "user",
                        "content": question
                    })

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["answer"]
                    })

                    if result["needs_human"]:

                        st.session_state.pending_question = question

                    st.rerun()

                except httpx.HTTPError as error:

                    st.error(f"API error: {error}")


    # ==================================
    # HUMAN SUPPORT ESCALATION
    # ==================================

    if st.session_state.pending_question:

        st.warning(
            "Human support is required. "
            "Please provide your registered email."
        )

        with st.form("escalation_form"):

            customer_email = st.text_input(
                "Registered Email Address"
            )

            submitted = st.form_submit_button(
                "Create Support Ticket"
            )

            if submitted:

                if (
                    "@" not in customer_email
                    or "." not in customer_email
                ):

                    st.error("Please enter a valid email address.")

                else:

                    with st.spinner("Creating support ticket..."):

                        try:

                            response = httpx.post(
                                f"{API_URL}/chat",
                                json={
                                    "question": st.session_state.pending_question,
                                    "conversation_id": st.session_state.conversation_id,
                                    "customer_email": customer_email
                                },
                                timeout=90
                            )

                            response.raise_for_status()

                            result = response.json()

                            if result["ticket_created"]:

                                confirmation = (
                                    "**Your support ticket has been created!**\n\n"
                                    f"- Ticket ID: `{result['ticket_id']}`\n"
                                    f"- Category: {result['category']}\n"
                                    "- Status: Open"
                                )

                                st.session_state.messages.append({
                                    "role": "assistant",
                                    "content": confirmation
                                })

                                st.session_state.pending_question = None

                                st.success("Ticket created successfully!")

                                st.rerun()

                            else:

                                st.error(
                                    result.get(
                                        "message",
                                        "Unable to create ticket."
                                    )
                                )

                        except httpx.HTTPError as error:

                            st.error(f"API error: {error}")


# ==================================
# CREATE TICKET
# ==================================

elif page == "Create Ticket":

    st.header("Create a Support Ticket")

    with st.form("ticket_form"):

        customer_email = st.text_input("Registered Email")

        category = st.selectbox(
            "Issue Category",
            [
                "Billing",
                "Account Access",
                "Technical Support",
                "General Support"
            ]
        )

        description = st.text_area("Describe your issue")

        submitted = st.form_submit_button("Create Ticket")

        if submitted:

            if (
                "@" not in customer_email
                or "." not in customer_email
                or not description.strip()
            ):

                st.warning("Please enter valid details.")

            else:

                try:

                    response = httpx.post(
                        f"{API_URL}/tickets",
                        json={
                            "customer_email": customer_email,
                            "category": category,
                            "description": description
                        },
                        timeout=30
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.success("Support ticket created!")

                    st.subheader(
                        f"Ticket ID: {result['ticket_id']}"
                    )

                    st.write(f"Status: {result['status']}")

                except httpx.HTTPError as error:

                    st.error(f"API error: {error}")


# ==================================
# TICKET DASHBOARD
# ==================================

elif page == "Ticket Dashboard":

    st.header("Support Ticket Dashboard")

    if st.button("Refresh Tickets"):

        st.rerun()

    try:

        response = httpx.get(
            f"{API_URL}/tickets",
            timeout=30
        )

        response.raise_for_status()

        tickets = response.json()["tickets"]

        st.metric(
            "Total Support Tickets",
            len(tickets)
        )

        if tickets:

            st.dataframe(
                tickets,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No support tickets found.")

    except httpx.HTTPError as error:

        st.error(f"Unable to load tickets: {error}")
