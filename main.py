import streamlit as st
import config

st.set_page_config(page_title="Cloth Matching", page_icon="👗", layout="wide")
st.title("👗 Cloth Matching")
st.caption("RAG-powered outfit matcher · Firestore · LLaVA · Mistral · Ollama")

# ─── Setup gate ─────────────────────────────────────────────────────────────
if not config.is_configured():
    st.error("⚙️ **Setup required** — Firebase credentials not found.")
    st.markdown("""
### Quick setup
1. Copy `.env.example` to `.env` and fill in your Firebase values:
```
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_CREDENTIALS_PATH=serviceAccountKey.json
```
2. Download `serviceAccountKey.json` from **Firebase Console → Project Settings → Service Accounts**.
3. Place it in the project root.
4. Make sure Ollama is running and models are pulled:
```bash
ollama pull llava
ollama pull mistral
ollama pull nomic-embed-text
```
5. Create a **Firestore Vector Index**: collection `clothing_articles`, field `embedding`, dimension `768`.
6. Restart the app.
    """)
    st.stop()

from src.firebase.storage import process_image
from src.analysis.vision import analyze_clothing
from src.embeddings.embedder import embed_text
from src.firebase.firestore import save_article, list_articles
from src.rag.pipeline import find_outfits

tab_add, tab_find, tab_browse = st.tabs(["➕ Add Clothing", "🔍 Find Outfits", "🗂 Browse Wardrobe"])

# ─── Tab 1: Add Clothing ────────────────────────────────────────────────────
with tab_add:
    st.header("Add Clothing Articles")
    st.write("Upload one or more clothing images. LLaVA will analyse each item and store it in your wardrobe.")

    uploaded_files = st.file_uploader(
        "Choose images (JPG or PNG)",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        if st.button("Analyse & Save", type="primary"):
            for uploaded_file in uploaded_files:
                with st.expander(f"Processing **{uploaded_file.name}** …", expanded=True):
                    col_img, col_info = st.columns([1, 2])
                    file_bytes = uploaded_file.read()

                    with col_img:
                        st.image(file_bytes, use_container_width=True)

                    with col_info:
                        with st.spinner("Compressing image …"):
                            image_data = process_image(file_bytes)

                        with st.spinner("Analysing with LLaVA …"):
                            analysis = analyze_clothing(file_bytes)

                        with st.spinner("Generating embedding …"):
                            embedding = embed_text(analysis["description"])

                        with st.spinner("Saving to Firestore …"):
                            article_data = {"image_data": image_data, **analysis}
                            doc_id = save_article(article_data, embedding)

                        st.success(f"Saved! (ID: `{doc_id}`)")
                        st.markdown(f"**Type:** {analysis.get('type','–').title()}")
                        st.markdown(f"**Gender:** {analysis.get('gender','–').title()}")
                        st.markdown(f"**Colors:** {', '.join(analysis.get('color', []))}")
                        st.markdown(f"**Style tags:** {', '.join(analysis.get('style_tags', []))}")
                        st.markdown(f"**Occasions:** {', '.join(analysis.get('occasion', []))}")
                        st.markdown(f"**Description:** _{analysis.get('description','')}_")

# ─── Tab 2: Find Outfits ─────────────────────────────────────────────────────
with tab_find:
    st.header("Find Outfits")
    st.write("Describe a style and pick a gender — Mistral will retrieve matching articles and build ranked outfit suggestions.")

    col_style, col_gender = st.columns([3, 1])
    with col_style:
        style_input = st.text_input(
            "Style",
            placeholder="e.g. casual streetwear, formal office, boho chic, athleisure …",
        )
    with col_gender:
        gender_input = st.selectbox("Gender", ["Male", "Female", "Unisex"])

    top_n = st.slider("Number of outfit suggestions", min_value=1, max_value=5, value=3)

    if st.button("Find Outfits", type="primary", disabled=not style_input):
        with st.spinner("Searching wardrobe and generating outfits …"):
            outfits = find_outfits(style_input, gender=gender_input.lower(), top_n=top_n)

        if not outfits:
            st.warning("No matching articles found. Add more clothing items first!")
        else:
            st.subheader(f"Top {len(outfits)} outfits for **{style_input}** ({gender_input})")
            for i, outfit in enumerate(outfits, 1):
                score = outfit.get("score", 0.0)
                explanation = outfit.get("explanation", "")
                articles = outfit.get("articles", [])

                with st.container(border=True):
                    header_col, score_col = st.columns([4, 1])
                    with header_col:
                        st.markdown(f"### Outfit {i}")
                    with score_col:
                        score_pct = int(score * 100)
                        color = "green" if score_pct >= 75 else "orange" if score_pct >= 50 else "red"
                        st.markdown(f"<h3 style='color:{color};text-align:right'>{score_pct}%</h3>", unsafe_allow_html=True)

                    if articles:
                        img_cols = st.columns(len(articles))
                        for col, article in zip(img_cols, articles):
                            with col:
                                st.image(article.get("image_data", ""), use_container_width=True)
                                st.caption(
                                    f"**{article.get('type','').title()}**  \n"
                                    f"{', '.join(article.get('color', []))}"
                                )

                    st.markdown(f"_{explanation}_")

# ─── Tab 3: Browse Wardrobe ──────────────────────────────────────────────────
with tab_browse:
    st.header("Browse Wardrobe")

    if st.button("Refresh"):
        st.rerun()

    with st.spinner("Loading wardrobe …"):
        articles = list_articles(limit=100)

    if not articles:
        st.info("Your wardrobe is empty. Add some clothing in the 'Add Clothing' tab!")
    else:
        st.write(f"**{len(articles)} articles** in your wardrobe")

        filter_col1, filter_col2 = st.columns(2)
        with filter_col1:
            type_filter = st.multiselect("Filter by type", ["top", "bottom", "shoes", "accessory", "outerwear"])
        with filter_col2:
            gender_filter = st.multiselect("Filter by gender", ["male", "female", "unisex"])

        filtered = articles
        if type_filter:
            filtered = [a for a in filtered if a.get("type") in type_filter]
        if gender_filter:
            filtered = [a for a in filtered if a.get("gender") in gender_filter]

        cols = st.columns(4)
        for idx, article in enumerate(filtered):
            with cols[idx % 4]:
                st.image(article.get("image_data", ""), use_container_width=True)
                st.caption(
                    f"**{article.get('type','').title()}** · {article.get('gender','').title()}  \n"
                    f"{', '.join(article.get('color', []))}  \n"
                    f"_{', '.join(article.get('style_tags', []))}_"
                )
