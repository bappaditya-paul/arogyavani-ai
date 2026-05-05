import streamlit as st
import pandas as pd
import folium
from pathlib import Path

# Local imports
from src.triage import ClinicalTriage
from src.doctor_recommender import recommend_doctors, get_available_cities, _load_doctors
from src.navigation import haversine

# ---------------------------------------------------------------------------
# Initialize triage model (once)
# ---------------------------------------------------------------------------
_triage = ClinicalTriage()


def extract_specialty(text: str) -> str:
    """Extract a medical specialty from user problem text.

    Uses the ClinicalTriage model if it returns a "specialty_needed" field;
    otherwise falls back to a simple keyword mapping.
    """
    try:
        result = _triage.extract_and_triage(text)
        specialty = result.get("specialty_needed")
        if specialty:
            return specialty.strip().lower()
    except Exception:
        pass

    # Extended keyword map for the Agartala dataset
    keyword_map = {
        "heart": "cardiologist",
        "chest": "cardiologist",
        "fever": "general physician",
        "pain": "general physician",
        "skin": "dermatologist",
        "eye": "ophthalmologist",
        "ear": "ent specialist",
        "nose": "ent specialist",
        "throat": "ent specialist",
        "child": "pediatrician",
        "baby": "pediatrician",
        "pregnant": "gynecologist",
        "women": "gynecologist",
        "stomach": "gastroenterologist",
        "bone": "orthopedist",
        "joint": "orthopedist",
        "brain": "neurologist",
        "nerve": "neurologist",
        "mental": "psychiatrist",
        "stress": "psychiatrist",
        "surgery": "surgeon",
        "tooth": "dentist",
        "teeth": "dentist"
    }
    lowered = text.lower()
    for kw, spec in keyword_map.items():
        if kw in lowered:
            return spec
            
    # Default fallback
    return "medicine specialist"

# ---------------------------------------------------------------------------
# Streamlit UI – simple white‑card design
# ---------------------------------------------------------------------------
st.set_page_config(page_title="ArogyaVani Doctor Finder", layout="centered")

# Inject minimal CSS for a premium white‑card look
card_style = """
    <style>
        .card {
            background: #ffffff;
            border-radius: 12px;
            padding: 2rem;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            max-width: 720px;
            margin: auto;
        }
        .title {
            font-family: 'Inter', sans-serif;
            font-weight: 600;
            font-size: 2rem;
            text-align: center;
            margin-bottom: 1.5rem;
        }
        .stButton > button {
            background-color: #0066ff;
            color: white;
            border-radius: 8px;
            padding: 0.5rem 1.2rem;
        }
    </style>
"""
st.markdown(card_style, unsafe_allow_html=True)

with st.container():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='title'>ArogyaVani Doctor Finder</div>", unsafe_allow_html=True)

    problem = st.text_area(
        "Describe your health problem (English)",
        height=150,
        placeholder="e.g., I have been experiencing severe chest pain for the past 2 hours",
    )
    city = st.selectbox("Select your city", options=get_available_cities())

    # Optional geographic coordinates – useful for distance‑based sorting
    col1, col2 = st.columns(2)
    with col1:
        lat_input = st.text_input("Your latitude (optional)", "")
    with col2:
        lng_input = st.text_input("Your longitude (optional)", "")

    if st.button("Find Best Doctors"):
        if not problem.strip():
            st.warning("Please describe your problem before searching.")
        else:
            with st.spinner("Analyzing problem and searching doctors…"):
                specialty = extract_specialty(problem)
                doctors_df = recommend_doctors(specialty, city)

                # If user supplied coordinates, compute distance and re‑sort
                if lat_input and lng_input:
                    try:
                        user_lat = float(lat_input)
                        user_lng = float(lng_input)
                        df = doctors_df.copy()
                        df["distance_km"] = df.apply(
                            lambda row: haversine(user_lat, user_lng, row["Latitude"], row["Longitude"]),
                            axis=1,
                        )
                        # Sort: open first, higher rating, then nearer distance
                        df = df.sort_values(["IsOpen", "Rating", "distance_km"], ascending=[False, False, True])
                        doctors_df = df.head(5)
                    except Exception as exc:
                        st.info(f"Could not compute distances: {exc}")

            if doctors_df.empty:
                st.info("No matching doctors found. Try a different city or refine your description.")
            else:
                # Prepare display table
                display_df = doctors_df.copy()
                display_df["Open"] = display_df["IsOpen"].map({True: "Yes", False: "No"})
                cols_to_show = ["Doctor Name", "Specialty", "Rating", "Open", "Address"]
                if "distance_km" in display_df.columns:
                    display_df["Distance (km)"] = display_df["distance_km"].round(2)
                    cols_to_show.append("Distance (km)")
                display_df = display_df[cols_to_show]
                display_df = display_df.rename(columns={
                    "Doctor Name": "Name",
                    "Specialty": "Specialty",
                    "Rating": "Rating",
                    "Address": "Address",
                })
                st.success(f"Top doctors for **{specialty.title()}** in **{city.title()}**:")
                st.table(display_df)

                # Show map if coordinates are available
                if lat_input and lng_input:
                    user_lat = float(lat_input)
                    user_lng = float(lng_input)
                    m = folium.Map(location=[user_lat, user_lng], zoom_start=12, tiles="OpenStreetMap")
                    folium.CircleMarker(
                        location=[user_lat, user_lng],
                        radius=7,
                        color="blue",
                        fill=True,
                        fill_color="blue",
                        fill_opacity=0.8,
                        popup="You are here",
                    ).add_to(m)
                    for _, row in doctors_df.iterrows():
                        popup_html = f"<b>{row['Doctor Name']}</b><br>Rating: {row['Rating']}<br>Open: {'Yes' if row['IsOpen'] else 'No'}"
                        folium.Marker(
                            location=[row["Latitude"], row["Longitude"]],
                            tooltip=row["Doctor Name"],
                            popup=folium.Popup(popup_html, max_width=250),
                            icon=folium.Icon(color="red", icon="plus-sign"),
                        ).add_to(m)
                    st.markdown("### Map of Recommended Doctors")
                    st.components.v1.html(m._repr_html_(), height=500)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# End of app
# ---------------------------------------------------------------------------
