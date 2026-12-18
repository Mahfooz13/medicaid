#Mahfooz
import json
import time
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Medicaid", page_icon="⚕️")

ADMIN_USERNAME = "Mahfooz"
ADMIN_PASSWORD = "admin123"


try:
    with open("users.json", "r") as file:
        users = json.load(file)
except FileNotFoundError:
    users = {
        ADMIN_USERNAME: {
            "password": ADMIN_PASSWORD,
            "role": "admin"
        }
    }

try:
    with open("conversations.json", "r") as file:
        conversations = json.load(file)
except FileNotFoundError:
    conversations = []

try:
    with open("country_codes.json", "r") as file:
        country_codes = json.load(file)
except FileNotFoundError:
    country_codes = {}

def save_users():
    with open("users.json", "w") as file:
        json.dump(users, file, indent=4)

def save_conversations():
    with open("conversations.json", "w") as file:
        json.dump(conversations, file, indent=4)

if ADMIN_USERNAME not in users:
    users[ADMIN_USERNAME] = {
        "password": ADMIN_PASSWORD,
        "role": "admin"
    }
    save_users()


def signup(role):
    st.subheader("Create an Account")

    username = st.text_input("Choose a username", key="signup_username")
    password = st.text_input("Choose a password", type="password", key="signup_password")
    phone = st.text_input(
        "Phone Number (include country code)",
        placeholder="+2348031234567",
        key="signup_phone"
    )

    if st.button("Sign Up"):
        country = get_country(phone)

        if username == "" or password == "" or phone.strip() == "":
            st.error("Please fill in all fields.")

        elif username in users:
            st.error("Username already exists.")

        elif len(password) < 8:
            st.error("Password must be at least 8 characters.")

        elif country is None:
            st.error("Invalid or unsupported country code.")

        else:
            phone = phone.replace(" ", "").replace("-", "")

            users[username] = {
                "password": password,
                "role": role.lower(),
                "phone": phone,
                "country": country
            }

            if role == "doctor":
                users[username]["specialization"] = st.session_state.get(
                    "doctor_specialization", ""
                )
                users[username]["qualifications"] = st.session_state.get(
                    "doctor_qualifications", ""
                )
                users[username]["status"] = "pending"

            save_users()

            if role == "doctor":
                st.success("Account created. Wait for admin approval.")
            else:
                st.success("Patient account created. You can now log in.")

def get_country(phone):
    phone = phone.replace(" ", "").replace("-", "")

    for code in sorted(country_codes, key=len, reverse=True):
        if phone.startswith(code):
            return country_codes[code]

    return None

def login():
    st.subheader("Login")

    username = st.text_input("Username", key="login_username")
    password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login"):
        if username in users:
            if users[username]["password"] == password:
                st.session_state["username"] = username
                st.rerun()

        st.error("Incorrect username or password.")


def admin_menu():
    st.header("Admin Dashboard")

    st.subheader("Doctor Applications")

    pending_doctors = []

    for username, user in users.items():
        if user["role"] == "doctor" and user.get("status") == "pending":
            pending_doctors.append(username)

    if len(pending_doctors) == 0:
        st.info("No pending doctor applications.")

    for doctor in pending_doctors:
        st.write("Doctor:", doctor)
        st.write("Specialization:", users[doctor].get("specialization", "Not provided"))
        st.write("Qualifications:", users[doctor].get("qualifications", "Not provided"))

        col1, col2 = st.columns(2)

        if col1.button("Approve", key=f"approve_{doctor}"):
            users[doctor]["status"] = "approved"
            save_users()
            st.success("Doctor approved.")
            st.rerun()

        if col2.button("Reject", key=f"reject_{doctor}"):
            users[doctor]["status"] = "rejected"
            save_users()
            st.warning("Doctor application rejected.")
            st.rerun()

        st.divider()

    st.subheader("Registered Users")

    for username, user in users.items():
        st.write(username, "-", user["role"].title())

        if user["role"] == "doctor":
            st.write("Status:", user.get("status", "pending"))

def doctor_menu(username):
    st.header("Doctor Dashboard")
    st.write("Welcome Dr.", username)

    if users[username].get("status") != "approved":
        st.warning("Your account has not been approved by the admin.")
        st.write("Current status:", users[username].get("status", "pending"))
        return

    st.success("Your account is approved.")

    st.subheader("Patient Conversations")

    doctor_conversations = []

    for conversation in conversations:
        if conversation["doctor"] == username:
            doctor_conversations.append(conversation)

    if len(doctor_conversations) == 0:
        st.info("You have no conversations yet.")
        return

    conversation_names = []

    for conversation in doctor_conversations:
        conversation_names.append(conversation["patient"])

    selected_patient = st.selectbox("Choose a patient", conversation_names)

    for conversation in doctor_conversations:
        if conversation["patient"] == selected_patient:
            chat_area(conversation, username)
            break


def patient_menu(username):
    st.header("Patient Dashboard")
    st.write("Welcome", username)

    st.subheader("Available Doctors")

    approved_doctors = []

    for doctor, user in users.items():
        if user["role"] == "doctor" and user.get("status") == "approved":
            approved_doctors.append(doctor)

    if len(approved_doctors) == 0:
        st.info("No verified doctors are available yet.")
    else:
        selected_doctor = st.selectbox("Choose a doctor", approved_doctors)

        if st.button("Start Conversation"):
            conversation_found = False

            for conversation in conversations:
                if (
                    conversation["patient"] == username
                    and conversation["doctor"] == selected_doctor
                ):
                    conversation_found = True
                    break

            if not conversation_found:
                conversations.append({
                    "patient": username,
                    "doctor": selected_doctor,
                    "messages": []
                })
                save_conversations()

            st.session_state["selected_doctor"] = selected_doctor
            st.rerun()

    st.divider()
    st.subheader("My Conversations")

    patient_conversations = []

    for conversation in conversations:
        if conversation["patient"] == username:
            patient_conversations.append(conversation)

    if len(patient_conversations) == 0:
        st.info("You have no conversations yet.")
        return

    doctor_names = []

    for conversation in patient_conversations:
        doctor_names.append(conversation["doctor"])

    selected_patient_doctor = st.selectbox(
        "Open conversation with",
        doctor_names,
        key="patient_conversation"
    )

    for conversation in patient_conversations:
        if conversation["doctor"] == selected_patient_doctor:
            chat_area(conversation, username)
            break


def load_conversations():
    try:
        with open("conversations.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def chat_area(conversation, username):
    st.subheader("Conversation")

    patient = conversation["patient"]
    doctor = conversation["doctor"]
    chat_key = f"{patient}_{doctor}"

    @st.fragment(run_every="2s")
    def render_messages():
        latest_conversations = load_conversations()
        current_messages = []

        for conv in latest_conversations:
            if conv["patient"] == patient and conv["doctor"] == doctor:
                current_messages = conv["messages"]
                break

        count_key = f"msg_count_{chat_key}"
        if count_key in st.session_state and len(current_messages) > st.session_state[count_key]:
            last_msg = current_messages[-1]
            if last_msg["sender"] != username:
                st.toast(f"New message from {last_msg['sender']}", icon="💬")
        st.session_state[count_key] = len(current_messages)

        with st.container(height=350):
            if not current_messages:
                st.caption("No messages yet. Say hello!")
            for message in current_messages:
                st.write(f"**{message['sender']}:** {message['text']}  \n*{message.get('time', '')}*")

    render_messages()

    with st.form(key=f"chat_form_{chat_key}", clear_on_submit=True):
        message_text = st.text_input("Write a message")
        submitted = st.form_submit_button("Send Message")

        if submitted:
            if message_text.strip() == "":
                st.warning("Please enter a message.")
            else:
                latest_conversations = load_conversations()
                for conv in latest_conversations:
                    if conv["patient"] == patient and conv["doctor"] == doctor:
                        conv["messages"].append({
                            "sender": username,
                            "text": message_text,
                            "time": datetime.now().strftime("%d/%m/%Y %H:%M")
                        })
                        break

                with open("conversations.json", "w") as file:
                    json.dump(latest_conversations, file, indent=4)

                st.rerun()



st.title("⚕️ Medicaid")
st.write("Connect with verified doctors and keep your conversations safe.")

if "username" not in st.session_state:
    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        login()

    with signup_tab:
        role_choice = st.selectbox(
            "Register as",
            ["patient", "doctor"],
            key="signup_role"
        )

        if role_choice == "doctor":
            st.text_input(
                "Medical Specialization",
                key="doctor_specialization"
            )
            st.text_area(
                "Qualifications",
                key="doctor_qualifications"
            )

        signup(role_choice)

else:
    username = st.session_state["username"]
    role = users[username]["role"]

    st.sidebar.write("Logged in as:", username)
    st.sidebar.write("Role:", role.title())

    if st.sidebar.button("Logout"):
        del st.session_state["username"]
        st.rerun()

    if role == "admin":
        admin_menu()

    elif role == "doctor":
        doctor_menu(username)

    elif role == "patient":
        patient_menu(username)
