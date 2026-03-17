import streamlit as st  
import google.generativeai as genai 
import os
from dotenv import load_dotenv
import json

# 1. Page Config
st.set_page_config(page_title="Chef AI-Xora", page_icon="👨‍🍳", layout="centered")

# --- THE "EVERYTHING-PROOF" CSS ---
st.markdown("""
    <style>
    /* 1. Backgrounds ko lock karna */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background-color: #1E1E1E !important;
    }

    /* 2. TEXT VISIBILITY FIX: Har jagah text ko Pure White kar do */
    /* !important aur webkit-text-fill dono use kiye hain taake theme override na kar sakay */
    h1, h2, h3, h4, h5, h6, p, li, span, label, div, .stMarkdown, [data-testid="stMarkdownContainer"] p {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

    /* 3. BUDGET BOX: White Background, Black Text (Taake digit nazar aaye) */
    div[data-testid="stNumberInput"] div[data-baseweb="input"] {
        background-color: #FFFFFF !important;
    }
    div[data-testid="stNumberInput"] input {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        font-weight: bold !important;
    }

    /* 4. SEARCH BAR: White Border aur Black Background */
    .stChatInputContainer textarea {
        border: 2px solid #FFFFFF !important;
        background-color: #000000 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

    /* 5. RESET BUTTON: Hover logic (Waisy Black, Hover pe White) */
    .stButton>button {
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        transition: all 0.3s ease-in-out;
    }
    .stButton>button:hover {
        background-color: #FFFFFF !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        border: 1px solid #000000 !important;
    }

    /* 6. SIDEBAR: Pure Black Background */
    [data-testid="stSidebar"], [data-testid="stSidebarContent"] {
        background-color: #000000 !important;
        border-right: 2px solid #FFFFFF !important;
    }

    /* 7. SCROLLBAR: White Color */
    ::-webkit-scrollbar { width: 10px; }
    ::-webkit-scrollbar-track { background: #1E1E1E; }
    ::-webkit-scrollbar-thumb { 
        background: #FFFFFF !important; 
        border-radius: 10px; 
    }

    /* 8. TABLE FIX: Recipe table ke cells ko target karna */
    table, th, td {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1px solid #444 !important;
    }
    thead th {
        background-color: #000000 !important;
        color: #D4AF37 !important; /* Headers ko Golden touch */
    }

    /* Bottom white area fix */
    [data-testid="stBottom"] > div {
        background-color: #1E1E1E !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. API Key Access
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
else:
    st.error("API Key missing! Please check your .env or secrets.")

# 3. Memory Logic
FILE_NAME = "chef_memory.json"

def load_data():
    if os.path.exists(FILE_NAME) and os.path.getsize(FILE_NAME) > 0:
        with open(FILE_NAME, "r") as f:
            return json.load(f)
    return []

def save_data(chat_history):
    new_memory = []
    for message in chat_history:
        new_memory.append({
            "role": message.role,
            "parts": [{"text": message.parts[0].text}]
        })       
    with open(FILE_NAME, "w") as diary:
        json.dump(new_memory, diary, indent=4)

# 4. Instructions
instructions = """
Role: Chef AI-Xora. 
Features: 1. Memory 2. Waste-Warrior 3. Budget-Conscious.
Output: Markdown Tables.
"""

# Quota bachane ke liye 1.5-flash use karein
model = genai.GenerativeModel(model_name='gemini-2.5-flash-lite', system_instruction=instructions)

# 5. Sidebar
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1830/1830839.png", width=100)
    st.title("👨‍🍳 Chef AI-Xora")
    st.markdown("---")
    st.write("**Developed by:** Laiba Naeem") 
    st.markdown("---")
    budget = st.number_input("Enter your Budget (Rs):", min_value=0, value=500, step=50)
    if st.button("🗑️ Reset Memory"):
        if os.path.exists(FILE_NAME):
            os.remove(FILE_NAME)
        st.rerun()

# 6. Main Chat
memory = load_data()
chat = model.start_chat(history=memory)

st.title("Strategic Kitchen Assistant 🥗")

for msg in chat.history:
    role = "user" if msg.role == "user" else "assistant"
    with st.chat_message(role):
        st.markdown(msg.parts[0].text)

user_input = st.chat_input("Ask Chef AI-Xora...")

if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            try:
                full_context = f"[Budget: Rs.{budget}] {user_input}"
                response = chat.send_message(full_context)
                st.markdown(response.text)
                save_data(chat.history)
            except Exception as e:
                st.error("Quota Over! Try after some time or with a new API Key.")