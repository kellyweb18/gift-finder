import streamlit as st
import google.generativeai as genai
import urllib.parse
from streamlit_mic_recorder import mic_recorder

# --- Config ---
# The secret key lives in a private "secrets" box, not in this file,
# so it stays safe even when the code is online.
try:
    GEMINI_KEY = st.secrets["GEMINI_KEY"]
except Exception:
    GEMINI_KEY = ""
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# Put your Amazon Associates tag here once you have one (e.g. "kelly0a-20").
# Leave blank for now — links still work, you just won't earn commission yet.
AMAZON_TAG = ""

def amazon_link(search_term):
    query = urllib.parse.quote_plus(search_term)
    url = f"https://www.amazon.com/s?k={query}"
    if AMAZON_TAG:
        url += f"&tag={AMAZON_TAG}"
    return url

def get_gift_ideas(description, occasion, budget):
    prompt = f"""You are a thoughtful gift-finding assistant. Suggest 8 specific gift ideas.

About the person: {description}
Occasion: {occasion}
Budget: {budget}

For each gift, give a short searchable product name and a one-sentence reason it's a good fit.
Format EXACTLY like this, one per line, nothing else:
Product Name | Reason it's a great gift

Keep product names simple and searchable (like "cold brew coffee maker" not a specific brand)."""

    response = model.generate_content(prompt)
    return response.text

def transcribe_audio(audio_bytes):
    """Send recorded voice to Gemini and get back the spoken words as text."""
    response = model.generate_content([
        "Transcribe the spoken words in this audio exactly. "
        "Return only the transcription, with no extra commentary or quotation marks.",
        {"mime_type": "audio/wav", "data": audio_bytes}
    ])
    return response.text.strip()

# --- Page ---
st.set_page_config(page_title="Gift Finder", page_icon="🎁")
st.title("🎁 Gift Finder")
st.write("Stuck on what to get someone? Describe them and get personalized gift ideas instantly.")

st.write("Who are you shopping for? Type it below, or tap the microphone, speak, then tap stop.")

# Microphone button — records your voice, then Gemini turns it into text.
audio = mic_recorder(
    start_prompt="🎤 Tap to speak",
    stop_prompt="⏹️ Stop recording",
    just_once=True,
    use_container_width=True,
    format="wav",
    key="mic"
)
if audio and audio.get("bytes"):
    with st.spinner("Turning your voice into words..."):
        try:
            heard = transcribe_audio(audio["bytes"])
            if heard:
                st.session_state.description = heard
        except Exception as e:
            st.error(f"Couldn't understand the recording: {e}")

description = st.text_area(
    "Who are you shopping for?",
    key="description",
    placeholder="e.g. My sister, 30, loves hiking, coffee, and true crime podcasts",
    label_visibility="collapsed"
)

col1, col2 = st.columns(2)
with col1:
    occasion = st.selectbox("Occasion", ["Birthday", "Christmas", "Anniversary", "Wedding", "Graduation", "Just because", "Other"])
with col2:
    budget = st.selectbox("Budget", ["Under $25", "$25–$50", "$50–$100", "$100–$200", "No limit"])

if st.button("Find Gifts 🎁", type="primary"):
    if not description.strip():
        st.warning("Tell me a little about the person first!")
    else:
        with st.spinner("Finding the perfect gifts..."):
            try:
                result = get_gift_ideas(description, occasion, budget)
                st.subheader("Here are some ideas:")
                for line in result.strip().split("\n"):
                    if "|" in line:
                        name, reason = line.split("|", 1)
                        name = name.strip().lstrip("0123456789.-) ").strip()
                        reason = reason.strip()
                        st.markdown(f"### {name}")
                        st.write(reason)
                        st.markdown(f"[🛒 Shop on Amazon]({amazon_link(name)})")
                        st.divider()
            except Exception as e:
                st.error(f"Something went wrong: {e}")
