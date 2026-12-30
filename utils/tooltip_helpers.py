import streamlit as st

from .translations import tip


def metric_with_tooltip(label, value, tooltip_key, lang):
    st.metric(label, value, help=tip(tooltip_key, lang))


def header_with_tooltip(text, tooltip_key, lang):
    st.markdown(f"### {text} :material/help:", help=tip(tooltip_key, lang))
