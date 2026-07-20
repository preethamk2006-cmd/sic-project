import io
import os
from datetime import datetime

import streamlit as st
from PIL import Image

try:
    from streamlit_drawable_canvas import st_canvas
except Exception:  # pragma: no cover
    st_canvas = None

from config import GENERATED_DIR, UPLOAD_DIR
from utils.ai_generator import AIGenerator
from utils.image_processor import ImageProcessor
from utils.prompt_builder import PromptBuilder
from utils.room_detector import RoomDetector
from utils.style_database import StyleDatabase


st.set_page_config(page_title="AI Interior Designer", page_icon="🏠", layout="wide")


@st.cache_resource
def get_generator() -> AIGenerator:
    return AIGenerator()


@st.cache_resource
def get_processor() -> ImageProcessor:
    return ImageProcessor()


@st.cache_resource
def get_style_db() -> StyleDatabase:
    return StyleDatabase()


@st.cache_resource
def get_room_detector() -> RoomDetector:
    return RoomDetector()


def inject_css() -> None:
    st.markdown(
        """
        <style>
        .stApp {background: linear-gradient(135deg, #0f172a 0%, #111827 40%, #1d4ed8 100%); color: #f8fafc;}
        .block-container {padding-top: 1rem;}
        .card {background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.12); border-radius: 18px; padding: 1rem; box-shadow: 0 10px 30px rgba(0,0,0,0.25);}
        .stButton>button {border-radius: 999px; background: linear-gradient(90deg, #3b82f6, #8b5cf6); color: white; border: none;}
        .stDownloadButton>button {border-radius: 999px; background: linear-gradient(90deg, #10b981, #14b8a6); color: white; border: none;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def rerun() -> None:
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def render_home_page() -> None:
    st.markdown("## AI Interior Designer")
    st.markdown("### Transform any room with intelligent AI-powered redesign")
    st.markdown("Bring your interiors to life with style-aware generation, smart recommendations, and polished visual outputs.")

    cols = st.columns([1.2, 0.8])
    with cols[0]:
        st.markdown(
            """
            <div class='card'>
                <h3>Why designers love it</h3>
                <ul>
                    <li>Upload a room photo and generate a fresh interior concept</li>
                    <li>Mask specific areas for targeted edits</li>
                    <li>Choose from premium styles, color palettes, and furniture ideas</li>
                    <li>Save every result to gallery and history</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with cols[1]:
        st.image("https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=900&q=80", use_container_width=True)

    st.markdown("### Highlights")
    high = st.columns(4)
    metrics = [
        ("25+", "Interior styles"),
        ("100%", "Responsive UI"),
        ("Local", "Gallery storage"),
        ("GPU/CPU", "Flexible backend"),
    ]
    for col, item in zip(high, metrics):
        with col:
            st.markdown(f"<div class='card'><h3>{item[0]}</h3><p>{item[1]}</p></div>", unsafe_allow_html=True)

    st.markdown("### Sample inspirations")
    sample_cols = st.columns(3)
    samples = [
        "https://images.unsplash.com/photo-1484154218962-a197022b5858?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=900&q=80",
    ]
    for col, url in zip(sample_cols, samples):
        with col:
            st.image(url, use_container_width=True)


def render_generate_page() -> None:
    processor = get_processor()
    style_db = get_style_db()
    room_detector = get_room_detector()

    st.markdown("## Generate Design")
    st.markdown("Upload a room photo, select your design intent, and generate an upgraded interior concept.")

    uploaded_file = st.file_uploader("Upload room image", type=["jpg", "jpeg", "png"])
    image = None
    if uploaded_file is not None:
        image = processor.load_image(uploaded_file)
        st.image(image, use_container_width=True, caption="Uploaded room")

    with st.sidebar:
        st.header("Design controls")
        room_type = st.selectbox("Room Type", room_detector.get_room_types())
        style = st.selectbox("Interior Style", style_db.get_styles())
        budget = st.selectbox("Budget", ["Low", "Medium", "Premium", "Luxury"])
        room_size = st.selectbox("Room Size", ["Small", "Medium", "Large"])
        preferred_colors = st.multiselect("Preferred Colors", style_db.get_colors())
        furniture_preferences = st.multiselect("Furniture Preferences", style_db.get_furniture())
        additional_instructions = st.text_area("Additional Instructions")
        st.checkbox("Use GPU", value=True, key="use_gpu")
        st.checkbox("Dark Mode", value=True, key="dark_mode")
        quality = st.slider("Image quality", 256, 1024, 800, 64)
        steps = st.slider("Inference Steps", 10, 50, 25)
        guidance_scale = st.slider("Guidance Scale", 3.0, 15.0, 7.5, 0.5)
        seed = st.number_input("Seed", 0, 100000, 42)
        st.divider()
        generate = st.button("Generate Design", use_container_width=True)

    if uploaded_file is None:
        st.info("Please upload an image to start generating a design.")
        return

    if st_canvas is not None and image is not None:
        st.markdown("### Mask editing")
        canvas_result = st_canvas(
            fill_color="rgba(255, 255, 255, 0.3)",
            stroke_width=20,
            background_color="#ffffff",
            background_image=image,
            update_streamlit=True,
            height=image.height,
            width=image.width,
            drawing_mode="freedraw",
            key="canvas",
        )
        if canvas_result is not None and canvas_result.image_data is not None:
            st.caption("Mask drawn for selective styling")
    else:
        st.caption("Mask drawing is unavailable in this environment. The generator will continue using the full image while preserving the room structure.")

    if generate:
        with st.spinner("Crafting your interior redesign..."):
            generator = get_generator()
            variants = []
            for index in range(3):
                seed_value = seed + index
                variant = generator.generate(
                    image=image,
                    room_type=room_type,
                    style=style,
                    budget=budget,
                    room_size=room_size,
                    colors=preferred_colors,
                    furniture=furniture_preferences,
                    instructions=additional_instructions,
                    steps=steps,
                    guidance_scale=guidance_scale,
                    seed=seed_value,
                    output_size=(quality, quality),
                    redesign_level="medium",
                )
                variants.append(variant)

            st.success("Design generated successfully")
            st.image(image, caption="Before", use_container_width=True)
            st.markdown("### Generated variations")
            cols = st.columns(3)
            for index, (col, variant) in enumerate(zip(cols, variants)):
                with col:
                    st.image(variant, caption=f"Variant {index + 1}", use_container_width=True)
                    buf = io.BytesIO()
                    variant.save(buf, format="PNG")
                    st.download_button(
                        "Download",
                        data=buf.getvalue(),
                        file_name=f"interior_variant_{index + 1}.png",
                        mime="image/png",
                        key=f"download_variant_{index + 1}",
                    )

            for index, variant in enumerate(variants):
                result_path = processor.save_generated(variant, prefix=f"design_{index + 1}")
                processor.save_history({
                    "date": datetime.now().isoformat(),
                    "original_path": processor.save_uploaded(uploaded_file, filename=f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uploaded_file.name}"),
                    "generated_path": result_path,
                    "prompt": f"{room_type} - {style} - {budget} - {room_size}",
                    "style": style,
                    "budget": budget,
                })
                processor.save_gallery({
                    "date": datetime.now().isoformat(),
                    "path": result_path,
                    "style": style,
                    "budget": budget,
                })

            compare = st.slider("Compare before/after", 0.0, 1.0, 0.5, 0.01)
            blended = Image.blend(image.convert("RGBA"), variants[0].convert("RGBA"), alpha=compare)
            st.image(blended, caption="Comparison preview", use_container_width=True)

            if st.button("Share Design"):
                st.info("Share this result through your preferred channel or save it to the gallery for later.")
            if st.button("Save to Gallery"):
                for variant in variants:
                    processor.save_gallery({
                        "date": datetime.now().isoformat(),
                        "path": processor.save_generated(variant, prefix="gallery_variant"),
                        "style": style,
                        "budget": budget,
                    })
                st.success("Saved variants to gallery")


def render_gallery_page() -> None:
    processor = get_processor()
    gallery = processor.load_gallery()
    st.markdown("## Gallery")
    if not gallery:
        st.info("No generated images yet.")
        return

    for item in gallery:
        cols = st.columns([1, 2])
        with cols[0]:
            if os.path.exists(item["path"]):
                st.image(item["path"], use_container_width=True)
        with cols[1]:
            st.write(f"Style: {item.get('style', 'N/A')}")
            st.write(f"Budget: {item.get('budget', 'N/A')}")
            st.write(f"Date: {item.get('date', 'N/A')}")
            if st.button(f"Delete {item['path']}", key=f"del_{item['path']}"):
                processor.delete_gallery_item(gallery.index(item))
                rerun()


def render_history_page() -> None:
    processor = get_processor()
    history = processor.load_history()
    st.markdown("## History")
    if not history:
        st.info("No history entries yet.")
        return
    for entry in history:
        st.markdown("---")
        st.write(f"Date: {entry.get('date', 'N/A')}")
        st.write(f"Style: {entry.get('style', 'N/A')}")
        st.write(f"Budget: {entry.get('budget', 'N/A')}")
        st.write(f"Prompt: {entry.get('prompt', 'N/A')}")
        if os.path.exists(entry.get("generated_path", "")):
            st.image(entry["generated_path"], use_container_width=True)


def render_about_page() -> None:
    st.markdown("## About")
    st.markdown("AI Interior Designer combines modern Streamlit UX with an AI image-to-image workflow to help users explore room redesigns instantly.")
    st.markdown("### Features")
    st.markdown("- Upload and preview room photos")
    st.markdown("- Draw a mask for focused editing")
    st.markdown("- Generate over 25 interior styles")
    st.markdown("- Save to gallery and history")


def main() -> None:
    inject_css()
    st.sidebar.image("https://images.unsplash.com/photo-1494526585095-c41746248156?auto=format&fit=crop&w=800&q=80", use_container_width=True)
    st.sidebar.title("AI Interior Designer")
    st.sidebar.caption("Production-ready interior design studio")

    nav_options = ["Home", "Generate Design", "Gallery", "History", "About"]
    page = st.sidebar.radio("Navigation", nav_options, index=0)

    if page == "Home":
        render_home_page()
    elif page == "Generate Design":
        render_generate_page()
    elif page == "Gallery":
        render_gallery_page()
    elif page == "History":
        render_history_page()
    else:
        render_about_page()


if __name__ == "__main__":
    main()
