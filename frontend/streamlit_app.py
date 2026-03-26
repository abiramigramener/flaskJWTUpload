import streamlit as st
import requests

API_URL = "http://127.0.0.1:5000"

st.title("🔐 Flask JWT + File Upload + CRUD Demo")
menu = ["Signup", "Login", "Upload File", "List Files", "CRUD Users"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Signup":
    st.subheader("Create a New Account")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Sign Up"):
        res = requests.post(f"{API_URL}/signup", json={"username": username, "password": password})
        st.write(res.json())

elif choice == "Login":
    st.subheader("Login to Get Token")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        res = requests.post(f"{API_URL}/login", data={"username": username, "password": password})
        if res.status_code == 200:
            token = res.json().get("access_token")
            st.session_state["token"] = token
            st.success("Logged in successfully!")
        else:
            st.error(res.json())

elif choice == "Upload File":
    token = st.session_state.get("token", None)

    if token:
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["png", "jpg", "jpeg", "gif", "mp4", "avi", "mov", "pdf", "xlsx", "xls", "csv"]
        )

        if uploaded_file:
            st.write("📂 Selected file:", uploaded_file.name)

        if st.button("Upload") and uploaded_file:
            headers = {"Authorization": f"Bearer {token}"}

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),  # ✅ IMPORTANT FIX
                    uploaded_file.type
                )
            }

            res = requests.post(
                f"{API_URL}/upload",
                headers=headers,
                files=files
            )

            st.write(res.json())
    else:
        st.warning("You must log in first.")

elif choice == "List Files":
    token = st.session_state.get("token", None)
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        res = requests.get(f"{API_URL}/files", headers=headers)
        st.write(res.json())
    else:
        st.warning("You must log in first.")

elif choice == "CRUD Users":
    token = st.session_state.get("token", None)
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        st.subheader("Get User")
        user_id = st.number_input("User ID", min_value=1, step=1)
        if st.button("Get User"):
            res = requests.get(f"{API_URL}/user/{user_id}", headers=headers)
            st.write(res.json())

        st.subheader("Update User")
        new_username = st.text_input("New Username")
        if st.button("Update User"):
            res = requests.put(f"{API_URL}/user/{user_id}", headers=headers, json={"username": new_username})
            st.write(res.json())

        st.subheader("Delete User")
        if st.button("Delete User"):
            res = requests.delete(f"{API_URL}/user/{user_id}", headers=headers)
            st.write(res.json())
    else:
        st.warning("You must log in first.")