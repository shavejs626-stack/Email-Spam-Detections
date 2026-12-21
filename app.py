import json
from pathlib import Path
import joblib, matplotlib.pyplot as plt, pandas as pd, seaborn as sns, streamlit as st
from spam_utils import clean_text, combine

st.set_page_config(page_title="Email Spam Detection", page_icon="📧")
ROOT = Path(__file__).parent

@st.cache_resource
def load():
    return (joblib.load(ROOT / "spam_model.joblib"),
            json.loads((ROOT / "metrics.json").read_text()))

try:
    model, info = load()
except Exception as e:
    st.error(f"Model load nahi hua. Files aur library versions check karo. {e}")
    st.stop()

def clear():
    st.session_state.subject = st.session_state.body = ""

st.title("Email Spam Detection")
st.write("Email ka subject aur body daalo. TF-IDF + SVM model batayega ki wo spam hai ya nahi.")
check, perf, data = st.tabs(["Check email", "Model performance", "Dataset"])

with check:
    st.text_input("Email subject", key="subject")
    st.text_area("Email body", key="body", height=220)
    a, b = st.columns(2)
    go = a.button("Predict", type="primary", use_container_width=True)
    b.button("Clear", on_click=clear, use_container_width=True)
    if go:
        text = combine(st.session_state.subject, st.session_state.body)
        if not clean_text(text):
            st.warning("Subject ya body me kuch text likho.")
        elif len(text) > 100_000:
            st.warning("Email bahut lambi hai. 1,00,000 characters se kam rakho.")
        else:
            try:
                if model.predict([text])[0] == 1:
                    st.error("Spam")
                else:
                    st.success("Not Spam (Ham)")
            except Exception as e:
                st.error(f"Prediction fail hui: {e}")

with perf:
    for col, (k, v) in zip(st.columns(4), info["metrics"].items()):
        col.metric(k, f"{v:.2%}")
    fig, ax = plt.subplots(figsize=(4, 3))
    sns.heatmap(info["cm"], annot=True, fmt="d", cmap="Blues", ax=ax,
                xticklabels=["Ham", "Spam"], yticklabels=["Ham", "Spam"])
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    st.pyplot(fig)
    st.code(info["report"])

with data:
    st.write("Source: Apache SpamAssassin Public Corpus (purani, mostly English emails).")
    st.write(f"Raw: {info['raw']} | Clean: {info['total']} | "
             f"Train: {info['train']} | Test: {info['test']}")
    st.bar_chart(pd.DataFrame({"Emails": [info["ham"], info["spam"]]}, index=["Ham", "Spam"]))
