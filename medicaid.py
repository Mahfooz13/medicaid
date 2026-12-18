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
    with open("announcements.json", "r") as file:
        announcements = json.load(file)
except FileNotFoundError:
    announcements = []

def save_announcements():
    with open("announcements.json", "w") as file:
        json.dump(announcements, file, indent=4)

def load_announcements():
    try:
        with open("announcements.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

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

def load_conversations():
    try:
        with open("conversations.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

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
    password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Login"):

        if username not in users:
            st.error("Incorrect username or password.")
            return

        if users[username]["password"] != password:
            st.error("Incorrect username or password.")
            return

        if users[username].get("banned", False):
            st.error("Your account has been banned.")
            return

        st.session_state["username"] = username
        st.rerun()



def show_announcements():
    @st.fragment(run_every="2s")
    def display():
        latest_announcements = load_announcements()

        if latest_announcements:
            st.subheader("📢 Announcements")

            for announcement in reversed(latest_announcements):
                st.info(
                    f"**Admin:** {announcement['message']}\n\n"
                    f"*{announcement['time']}*"
                )

    display()

def admin_menu():
    st.header("Admin Dashboard")
    show_announcements()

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
    st.subheader("📢 Send Announcement")

    with st.form("announcement_form"):
        announcement_text = st.text_area(
            "Message everyone",
            placeholder="Write an announcement..."
        )

        send_announcement = st.form_submit_button("Send Announcement")

        if send_announcement:
            if announcement_text.strip() == "":
                st.warning("Please enter a message.")
            else:
                announcements.append({
                    "message": announcement_text.strip(),
                    "time": datetime.now().strftime("%d/%m/%Y %H:%M")
                })

                save_announcements()

                st.success("Announcement sent to everyone!")
                st.rerun()


    st.divider()
    st.subheader("Registered Users")

    for username, user in users.items():

        if user["role"] == "admin":
            continue

        st.write(f"**{username}** - {user['role'].title()}")

        if user["role"] == "doctor":
            st.write("Status:", user.get("status", "pending"))

        if user.get("banned", False):
            st.error("This user is banned.")

            if st.button("Unban User", key=f"unban_{username}"):
                users[username]["banned"] = False
                save_users()
                st.success(f"{username} has been unbanned.")
                st.rerun()

        else:
            if st.button("Ban User", key=f"ban_{username}"):
                users[username]["banned"] = True
                save_users()
                st.warning(f"{username} has been banned.")
                st.rerun()

    
    
    st.divider()
    st.subheader("💬 All Patient Conversations")

    latest_conversations = load_conversations()

    if len(latest_conversations) == 0:
        st.info("There are no conversations yet.")

    else:
        all_conversations_file = json.dumps(
            latest_conversations,
            indent=4,
            ensure_ascii=False
        )

        st.download_button(
            label="Download All Conversations",
            data=all_conversations_file,
            file_name="all_conversations.json",
            mime="application/json"
        )

        st.divider()

        conversation_labels = []

        for conversation in latest_conversations:
            label = (
                f"{conversation['patient']} "
                f"↔ Dr. {conversation['doctor']}"
            )
            conversation_labels.append(label)

        selected_index = st.selectbox(
            "Select a conversation",
            range(len(latest_conversations)),
            format_func=lambda i: conversation_labels[i]
        )

        selected_conversation = latest_conversations[selected_index]

        st.write("Patient:", selected_conversation["patient"])
        st.write("Doctor:", selected_conversation["doctor"])

        st.subheader("Conversation History")

        messages = selected_conversation.get("messages", [])

        if len(messages) == 0:
            st.info("This conversation has no messages yet.")

        else:
            with st.container(height=400):
                for message in messages:
                    st.write(
                        f"**{message['sender']}:** {message['text']}"
                    )
                    st.caption(message.get("time", ""))
                    st.divider()

        selected_file = json.dumps(
            selected_conversation,
            indent=4,
            ensure_ascii=False
        )

        st.download_button(
            label="Download This Conversation",
            data=selected_file,
            file_name=(
                f"conversation_{selected_conversation['patient']}_"
                f"{selected_conversation['doctor']}.json"
            ),
            mime="application/json",
            key="download_selected_conversation"
        )

def doctor_menu(username):
    st.header("Doctor Dashboard")
    show_announcements()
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
 
    st.divider()
    st.subheader("📝 Create a Doctor's Note")

    with st.form(key=f"doctor_note_form_{username}_{selected_patient}"):

        note_text = st.text_area(
            "Write the doctor's note",
            placeholder="Enter the details of the note..."
        )

        submit_note = st.form_submit_button("Save Doctor's Note")

        if submit_note:
            if note_text.strip() == "":
                st.warning("Please write the note first.")

            else:
                notes = load_doctor_notes()

                notes.append({
                    "patient": selected_patient,
                    "doctor": username,
                    "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "note": note_text.strip()
                })

                save_doctor_notes(notes)

                st.success("Doctor's note saved successfully!")
                st.rerun()


def patient_menu(username):
    st.header("Patient Dashboard")
    show_announcements()
    st.write("Welcome", username)

    st.subheader("Available Doctors")

    approved_doctors = []

    for doctor, user in users.items():
        if user["role"] == "doctor" and user.get("status") == "approved":
            approved_doctors.append(doctor)

    if len(approved_doctors) == 0:
        st.info("No verified doctors are available yet.")
    else:
        selected_doctor = st.selectbox(
            "Choose a doctor",
            approved_doctors
        )

        st.write(
            "Specialization:",
            users[selected_doctor].get("specialization", "Not provided")
        )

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
    st.subheader("💬 My Conversations")

    patient_conversations = []

    for conversation in conversations:
        if conversation["patient"] == username:
            patient_conversations.append(conversation)

    if len(patient_conversations) == 0:
        st.info("You have no conversations yet.")
    else:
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

    st.divider()
    st.subheader("📄 My Doctor's Notes")

    patient_notes = load_doctor_notes()

    my_notes = []

    for note in patient_notes:
        if note["patient"] == username:
            my_notes.append(note)

    if len(my_notes) == 0:
        st.info("You do not have any doctor's notes yet.")

    else:
        for i, note in enumerate(my_notes):

            st.write(f"**Doctor:** Dr. {note['doctor']}")
            st.write(f"**Date:** {note['date']}")
            st.write(note["note"])

            note_document = (
                "MEDICAID - DOCTOR'S NOTE\n\n"
                f"Patient: {note['patient']}\n"
                f"Doctor: Dr. {note['doctor']}\n"
                f"Date: {note['date']}\n\n"
                "Doctor's Note:\n"
                f"{note['note']}\n"
            )

            st.download_button(
                label="Download Doctor's Note",
                data=note_document,
                file_name=f"doctors_note_{i + 1}.txt",
                mime="text/plain",
                key=f"download_note_{i}"
            )

            st.divider()



def load_doctor_notes():
    try:
        with open("doctors_notes.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

def save_doctor_notes(notes):
    with open("doctors_notes.json", "w") as file:
        json.dump(notes, file, indent=4)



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

    if username not in users:
        del st.session_state["username"]
        st.rerun()

    if users[username].get("banned", False):
        st.error("Your account has been banned.")
        del st.session_state["username"]
        st.rerun()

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
