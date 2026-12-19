import streamlit as st
from memory.hindsight_memory import remember, recall_history
from agents.detection import detect
from agents.investigation import investigate
from agents.response import respond

st.title("CyberSentinel AI")
user = st.text_input("User", "ravi")
city = st.text_input("City", "Mumbai")
device = st.selectbox("Device", ["Windows laptop", "Android phone", "Unknown device"])
hour = st.slider("Login hour", 0, 23, 11)

if st.button("Analyze login"):
    login = {"user": user, "city": city, "device": device, "hour": hour}
    history = recall_history(user) if use_memory else []
    score, reasons = detect(login, history)
    st.session_state.case = (login, score, reasons, history,
                             investigate(login, reasons, history))

if "case" in st.session_state:
    login, score, reasons, history, explanation = st.session_state.case
    st.metric("Risk score", score)
    st.write("Action:", respond(score))
    st.write("Reasons:", ", ".join(reasons) or "None")
    st.info(explanation)
    with st.expander("What memory recalled"):
        st.write(history)

    safe, attack = st.columns(2)
    details = f"user {login['user']} login from {login['city']} on {login['device']}"
    if safe.button("Mark safe"):
        remember(f"Verified safe: {details}.")
        st.success("Saved. Analyze again to see the change.")
    if attack.button("Mark attack"):
        remember(f"Confirmed attack: {details}.")
        st.warning("Saved as an attack.")
        use_memory = st.toggle("Use memory", True)