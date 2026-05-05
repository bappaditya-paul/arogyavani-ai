import folium
import pandas as pd
import math


def haversine(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance between two points (kilometers)."""
    R = 6371  # Earth radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def find_nearest_hospitals(df: pd.DataFrame, user_lat: float, user_lng: float, n: int = 5) -> pd.DataFrame:
    """Return the *n* nearest hospitals to the user's coordinates.

    The CSV dataset must contain `Latitude` and `Longitude` columns.
    """
    df = df.copy()
    df["distance_km"] = df.apply(
        lambda row: haversine(user_lat, user_lng, row["Latitude"], row["Longitude"]), axis=1
    )
    nearest = df.nsmallest(n, "distance_km")
    return nearest


def create_hospital_map(user_lat: float, user_lng: float, hospitals_df: pd.DataFrame) -> folium.Map:
    """Create a Folium map centered on the user with hospital markers.

    Each hospital marker displays the name (if available), rating and distance.
    """
    # Base map centered on user location using OpenStreetMap tiles (no API key needed)
    base_map = folium.Map(location=[user_lat, user_lng], zoom_start=12, tiles="OpenStreetMap")

    # Add a marker for the user's location
    folium.CircleMarker(
        location=[user_lat, user_lng],
        radius=7,
        color="blue",
        fill=True,
        fill_color="blue",
        fill_opacity=0.8,
        popup="You are here",
    ).add_to(base_map)

    # Add hospital markers
    for _, row in hospitals_df.iterrows():
        popup_html = f"<b>Rating:</b> {row.get('Rating', 'N/A')}<br>"
        popup_html += f"<b>Reviews:</b> {row.get('Number of Reviews', 'N/A')}<br>"
        popup_html += f"<b>Distance:</b> {row['distance_km']:.2f} km"
        folium.Marker(
            location=[row["Latitude"], row["Longitude"]],
            tooltip=row.get("Hospital Name", "Hospital"),
            popup=folium.Popup(popup_html, max_width=250),
            icon=folium.Icon(color="red", icon="plus-sign"),
        ).add_to(base_map)

    return base_map
