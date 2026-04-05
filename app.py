import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(page_title="Netflix Dashboard", layout="wide")

# -------------------------
# ULTRA NETFLIX UI
# -------------------------
st.markdown("""
<style>

/* Background */
.stApp {
    background: linear-gradient(180deg, #141414, #000000);
    color: white;
}

/* Headings */
h1, h2, h3, h4 {
    color: #E50914;
    font-weight: 600;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #0b0b0b;
}

/* KPI Cards */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 15px;
    border: 1px solid rgba(255,255,255,0.1);
    transition: 0.3s;
}

[data-testid="stMetric"]:hover {
    transform: scale(1.05);
}

/* Section spacing */
.block-container {
    padding-top: 1rem;
}

/* Chart titles */
h5 {
    text-align: center;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# LOAD DATA
# -------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")

    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
    df['year_added'] = df['date_added'].dt.year

    df = df.dropna(subset=['year_added'])

    df['country'] = df['country'].fillna("Unknown").str.split(',').str[0]
    df['rating'] = df['rating'].fillna("Unknown")

    return df

df = load_data()

# -------------------------
# SIDEBAR
# -------------------------
st.sidebar.title("🎛️ Filters")

search = st.sidebar.text_input("🔍 Search")

type_filter = st.sidebar.multiselect("Type", df['type'].unique(), df['type'].unique())

year_filter = st.sidebar.slider(
    "Year",
    int(df['year_added'].min()),
    int(df['year_added'].max()),
    (int(df['year_added'].min()), int(df['year_added'].max()))
)

rating_filter = st.sidebar.multiselect("Rating", df['rating'].unique(), df['rating'].unique())

# -------------------------
# FILTER DATA
# -------------------------
filtered_df = df[
    (df['type'].isin(type_filter)) &
    (df['year_added'].between(year_filter[0], year_filter[1])) &
    (df['rating'].isin(rating_filter))
]

if search:
    filtered_df = filtered_df[
        filtered_df['title'].str.contains(search, case=False, na=False)
    ]

if filtered_df.empty:
    st.warning("No data found")
    st.stop()

# -------------------------
# HEADER
# -------------------------
st.markdown("<h1>🎬 NETFLIX ANALYTICS</h1>", unsafe_allow_html=True)

# -------------------------
# KPIs
# -------------------------
c1, c2, c3, c4 = st.columns(4)

c1.metric("Titles", len(filtered_df))
c2.metric("Movies", len(filtered_df[filtered_df['type']=="Movie"]))
c3.metric("TV Shows", len(filtered_df[filtered_df['type']=="TV Show"]))
c4.metric("Countries", filtered_df['country'].nunique())

# -------------------------
# CHART FUNCTION
# -------------------------
def plot(series, kind='bar'):
    fig, ax = plt.subplots(figsize=(3.2,2.2), facecolor="#141414")
    series.plot(kind=kind, color="#E50914", ax=ax)
    ax.set_facecolor("#141414")
    ax.tick_params(colors='white', labelsize=6)
    ax.set_xlabel("")
    ax.set_ylabel("")
    st.pyplot(fig)

# -------------------------
# GRID (4x2)
# -------------------------

# ROW 1
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("##### Content Type")
    plot(filtered_df['type'].value_counts())

with col2:
    st.markdown("##### Growth")
    plot(filtered_df['year_added'].value_counts().sort_index(), 'line')

with col3:
    st.markdown("##### Countries")
    plot(filtered_df['country'].value_counts().head(10))

with col4:
    st.markdown("##### Ratings")
    plot(filtered_df['rating'].value_counts())

# ROW 2
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("##### Directors")
    temp = filtered_df.copy()
    temp['director'] = temp['director'].fillna("Unknown")
    plot(temp['director'].value_counts().head(10))

with col2:
    st.markdown("##### Actors")
    temp = filtered_df.copy()
    temp['cast'] = temp['cast'].fillna("").str.split(',')
    cast_df = temp.explode('cast')
    plot(cast_df['cast'].value_counts().head(10))

with col3:
    st.markdown("##### Duration")
    movies = filtered_df[filtered_df['type']=="Movie"].copy()
    movies['duration'] = movies['duration'].str.extract('(\d+)').astype(float)
    plot(movies['duration'], 'hist')

with col4:
    st.markdown("##### Country vs Type")
    heat = pd.crosstab(filtered_df['country'], filtered_df['type']).head(10)
    fig, ax = plt.subplots(figsize=(3.2,2.2))
    sns.heatmap(heat, annot=True, fmt='d', ax=ax)
    st.pyplot(fig)

# -------------------------
# FOOTER
# -------------------------
st.markdown("---")
st.caption("Netflix Dashboard | Built with Streamlit | Data from Kaggle")