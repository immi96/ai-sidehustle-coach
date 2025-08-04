import streamlit as st
import os
from dotenv import load_dotenv
import requests
import json

# Option 1: Anthropic Claude API
def get_claude_response(prompt, api_key):
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01"
    }
    data = {
        "model": "claude-3-sonnet-20240229",
        "max_tokens": 1000,
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(url, headers=headers, json=data)
    return response.json()["content"][0]["text"]

# Option 2: Google Gemini API (KOSTENLOS!)
def get_gemini_response(prompt, api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}"
    data = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    response = requests.post(url, json=data)
    return response.json()["candidates"][0]["content"]["parts"][0]["text"]

# Option 3: Groq API (SEHR SCHNELL!)
def get_groq_response(prompt, api_key):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "mixtral-8x7b-32768",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    }
    response = requests.post(url, headers=headers, json=data)
    return response.json()["choices"][0]["message"]["content"]

# Option 4: Hugging Face (KOSTENLOS!)
def get_huggingface_response(prompt, api_key):
    url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large"
    headers = {"Authorization": f"Bearer {api_key}"}
    data = {"inputs": prompt}
    response = requests.post(url, headers=headers, json=data)
    return response.json()[0]["generated_text"]

load_dotenv()

# Wähle deine bevorzugte API
API_PROVIDER = "gemini"  # Ändere zu: "claude", "groq", "huggingface"

# API Keys für verschiedene Provider
api_keys = {
    "claude": os.getenv("ANTHROPIC_API_KEY"),
    "gemini": os.getenv("GOOGLE_API_KEY"),  # Kostenlos bei Google AI Studio
    "groq": os.getenv("GROQ_API_KEY"),      # Kostenlos verfügbar
    "huggingface": os.getenv("HUGGINGFACE_API_KEY")  # Kostenlos
}

st.set_page_config(page_title="AI Side Hustle Coach", layout="centered")
st.title("💼 AI Side Hustle Coach")
st.write("Tell me about yourself and get 3 personalized side hustle ideas.")

# API Provider Auswahl
with st.sidebar:
    st.header("⚙️ Settings")
    selected_provider = st.selectbox(
        "Choose AI Provider:", 
        ["gemini", "claude", "groq", "huggingface"],
        help="Gemini ist kostenlos und sehr gut!"
    )
    
    if selected_provider == "gemini":
        st.info("🎉 Gemini ist kostenlos! Hol dir deinen Key bei Google AI Studio")
        st.link_button("Get Gemini API Key", "https://makersuite.google.com/app/apikey")
    elif selected_provider == "groq":
        st.info("⚡ Groq ist super schnell und günstig!")
        st.link_button("Get Groq API Key", "https://console.groq.com/keys")

with st.form("input_form"):
    interests = st.text_input("Your interests (e.g. writing, fitness, crypto)")
    time_per_day = st.text_input("Free time per day (e.g. 2 hours)")
    income_goal = st.text_input("Monthly income goal (e.g. $1000)")
    submitted = st.form_submit_button("Get My Ideas")

if submitted:
    api_key = api_keys.get(selected_provider)
    
    if not api_key:
        st.error(f"❌ {selected_provider.upper()}_API_KEY not found in .env file!")
        st.code(f"""
# Add to your .env file:
{selected_provider.upper()}_API_KEY=your_key_here
        """)
    else:
        with st.spinner("Thinking..."):
            prompt = f"""
            I want to earn {income_goal} per month. I have {time_per_day} free per day.
            My interests are: {interests}.
            
            Suggest 3 specific, realistic and creative side hustles I could start.
            For each idea, include:
            - A short description (2-3 sentences)
            - Tools or platforms I should use
            - 5 concrete steps to start
            - Realistic timeline to reach my income goal
            - Potential challenges and how to overcome them
            
            Format your response with clear headers and bullet points.
            """
            
            try:
                if selected_provider == "claude":
                    result = get_claude_response(prompt, api_key)
                elif selected_provider == "gemini":
                    result = get_gemini_response(prompt, api_key)
                elif selected_provider == "groq":
                    result = get_groq_response(prompt, api_key)
                elif selected_provider == "huggingface":
                    result = get_huggingface_response(prompt, api_key)
                
                st.markdown("### 🔍 Your Personalized Hustle Ideas:")
                st.markdown(result)
                
                # Bonus Feature: Save results
                if st.button("💾 Save Results"):
                    with open("hustle_ideas.txt", "w") as f:
                        f.write(f"Interests: {interests}\n")
                        f.write(f"Time: {time_per_day}\n")
                        f.write(f"Goal: {income_goal}\n\n")
                        f.write(result)
                    st.success("Results saved to hustle_ideas.txt!")
                    
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Try switching to a different API provider in the sidebar")

# Footer mit Tipps
st.markdown("---")
st.markdown("### 💡 Pro Tips:")
st.markdown("""
- **Gemini** ist kostenlos und sehr gut für Business Advice
- **Groq** ist extrem schnell (perfekt für Production)
- **Claude** ist excellent für strukturierte Antworten
- Du kannst zwischen APIs wechseln ohne Code zu ändern!
""")