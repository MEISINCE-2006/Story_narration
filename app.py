import streamlit as st
import os
from backend import generate_story, extract_scenes, process_scene

st.set_page_config(page_title="AI Story Generator", layout="centered")

st.title("🎬 AI Story Generator (Stable Version ✅)")
if "story" not in st.session_state:
    st.session_state.story = None
    st.session_state.scenes = None
idea = st.text_input("Enter your story idea:")
if st.button("Generate Story"):
    if idea.strip() == "":
        st.warning("Please enter a story idea")
    else:
        with st.spinner("Generating story..."):
            story = generate_story(idea)
            scenes = extract_scenes(story)

            st.session_state.story = story
            st.session_state.scenes = scenes
if st.session_state.story:
    st.subheader("📖 Story")
    st.write(st.session_state.story)

    st.subheader("🎬 Scenes")

    for i, scene in enumerate(st.session_state.scenes):

        st.markdown(f"### Scene {i+1}")
        st.write(scene)

        if st.button(f"Generate Media for Scene {i+1}", key=i):

            result = process_scene(scene, i)

            if os.path.exists(result["image"]):
                st.image(result["image"])
            else:
                st.warning("Image not generated")

            st.audio(result["audio"])

        st.markdown("---")