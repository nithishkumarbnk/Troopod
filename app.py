import streamlit as st
import requests
from bs4 import BeautifulSoup
from google import genai
from google.genai import types
from PIL import Image

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
st.set_page_config(page_title="Troopod AI CRO", layout="wide")


def scrape_landing_page(url):
    """Scrapes the core text elements from a URL."""
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.content, "html.parser")

        # Extracting key CRO elements
        h1 = [h.text.strip() for h in soup.find_all("h1") if h.text.strip()]
        h2 = [h.text.strip() for h in soup.find_all("h2") if h.text.strip()]
        buttons = [
            b.text.strip()
            for b in soup.find_all(["button", "a"])
            if b.text.strip() and (b.name == "button" or "btn" in b.get("class", []))
        ]

        return {"h1": h1, "h2": h2, "buttons": buttons}
    except Exception as e:
        return {"error": str(e)}


def generate_personalized_copy(scraped_data, uploaded_image):
    """Sends the ad image and original copy to Gemini for rewriting."""
    img = Image.open(uploaded_image)

    prompt = f"""
    You are an expert Conversion Rate Optimization (CRO) Product Manager.
    Your goal is to personalize a landing page's copy to perfectly match the provided Ad Creative.
    
    Here are the original Landing Page text elements:
    {scraped_data}
    
    Analyze the uploaded Ad Creative image. Extract its core value proposition, tone, and offer.
    Then, rewrite the H1, H2s, and Button text to align with the Ad.
    Keep the length of the text similar to the original to prevent UI breakage.
    
    Output the results clearly in Markdown format, comparing the Original vs. the New Personalized version.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, img],
        config=types.GenerateContentConfig(temperature=0.3),
    )
    return response.text


st.title("🚀 Troopod Ad-to-Landing Page Personalizer")
st.markdown(
    "Upload an Ad Creative and paste a Landing Page URL. We'll extract the core text and rewrite it to match the ad's intent, proving the concept without breaking the UI."
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Inputs")
    uploaded_image = st.file_uploader(
        "Upload Ad Creative (JPG/PNG)", type=["jpg", "jpeg", "png"]
    )
    target_url = st.text_input("Landing Page URL", placeholder="https://example.com")
    run_button = st.button("Generate Personalized Page", type="primary")

with col2:
    st.subheader("2. Ad Preview")
    if uploaded_image:
        image_bytes = uploaded_image.getvalue()
        st.image(image_bytes, caption="Ad Creative", width="stretch")

if run_button and uploaded_image and target_url:
    with st.spinner("Scraping Landing Page..."):
        scraped_content = scrape_landing_page(target_url)

    if "error" in scraped_content:
        st.error(
            f"Could not scrape URL. Error: {scraped_content['error']}. Try a different, simpler URL."
        )
    else:
        st.success("Page scraped successfully!")

        with st.spinner("Gemini is analyzing the Ad and personalizing copy..."):
            try:
                result = generate_personalized_copy(scraped_content, uploaded_image)

                st.divider()
                st.subheader("✨ Results: DOM Text Replacement Map")
                st.info(
                    "In production, these new text nodes would be mapped back to the DOM, ensuring CSS/HTML structure remains 100% intact."
                )
                st.markdown(result)
            except Exception as e:
                st.error(f"An error occurred with the AI generation: {e}")
