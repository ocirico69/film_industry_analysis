import streamlit as st
import plotly.express as px
import pandas as pd
import os
import warnings
import numpy as np

warnings.filterwarnings("ignore")

st.set_page_config(page_title="📽️ Netflix", layout="wide")
st.title("🎞️ Analisa Netflix")
st.markdown(
    "<style>div.block-container{padding-top:2rem;}</style>", unsafe_allow_html=True
)
os.chdir(r"D:\PHYTON\WPy64-31180\visdat")

try:
    df = pd.read_excel("netflix.xlsx")
except FileNotFoundError:
    st.error("file tidak ditemukan.")
except Exception as e:
    st.error(f"An error occurred: {e}")

def filtering(data):
    filtData = data.copy()
    
    # Filter by type
    tipe = st.sidebar.multiselect(
        "Tipe", data["mov_type"].dropna().unique()
    )
    if tipe:
        filtData = filtData[filtData["mov_type"].isin(tipe)]
    
    # Filter by rating
    rate = st.sidebar.multiselect(
        "Rating", filtData["rating"].dropna().unique()
    )
    if rate:
        filtData = filtData[filtData["rating"].isin(rate)]
        
    # Filter by genre
    all_Genre = set()
    for genre_list in filtData["listed_in"]:
        listed_in = genre_list.split(", ")
        all_Genre.update(listed_in)

    all_Genre = sorted([listed for listed in all_Genre if listed])

    selected_genre = st.sidebar.multiselect("Genre", all_Genre)

    if selected_genre:
        mask = filtData["listed_in"].apply(
            lambda x: any(listed in x for listed in selected_genre)
        )
        filtData = filtData[mask & (filtData["listed_in"] != "")]
        
    # Filter by director
    direct = st.sidebar.multiselect(
        "Director", filtData["director"].dropna().unique()
    )
    if direct:
        filtData = filtData[filtData["director"].isin(direct)]
    
    # Filter by actor
    all_Actor = sorted({actor for actor_list in filtData["cast"] if pd.notna(actor_list) for actor in actor_list.split(", ") if actor})

    selected_Actor = st.sidebar.multiselect("cast", all_Actor)

    if selected_Actor:
        filtData = filtData[filtData["cast"].apply(
            lambda x: any(actor in x.split(", ") for actor in selected_Actor) if pd.notna(x) else False
        )]

    # Filter by country
    all_Country = sorted({country for country_list in filtData["country"] if pd.notna(country_list) for country in country_list.split(", ") if country})

    selected_country = st.sidebar.multiselect("country", all_Country)

    if selected_country:
        filtData = filtData[filtData["country"].apply(
            lambda x: any(country in x.split(", ") for country in selected_country) if pd.notna(x) else False
        )]
        
    return filtData

st.sidebar.header("Filter Movie:")
if 'df' in locals():
    data_filt = filtering(df)

    unique_titles = data_filt['title'].nunique()
    unique_actors = data_filt['cast'].str.split(', ').explode().nunique()
    unique_directors = data_filt['director'].nunique()
    unique_countries = data_filt['country'].nunique()

    st.markdown("""
        <style>
        .metric-card {
            background-color: #0000;
            border-left: 5px solid #103F7A;
            border-radius: 5px;
            padding: 10px;
            box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
            margin: 10px;
        }
        </style>
        """, unsafe_allow_html=True) 
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card"><h3>Titles</h3><p>{unique_titles}</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h3>Actors</h3><p>{unique_actors}</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><h3>Directors</h3><p>{unique_directors}</p></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><h3>Countries</h3><p>{unique_countries}</p></div>', unsafe_allow_html=True)

    # Create tabs for different charts
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Top", "Top Ratings", "Type Distribution", "Genre Popularity", "Release Year Trends"])

    with tab1:
        actor_counts = data_filt['cast'].str.split(', ').explode().value_counts().reset_index()
        actor_counts.columns = ['Actor', 'Film Dibintangi']

        top_actors = actor_counts.head(5)

        fig = px.bar(
            top_actors, 
            x='Film Dibintangi', 
            y='Actor', 
            title='Top 5 Aktor berdasarkan Banyaknya Film yang Dibintangi',
            template="seaborn",
            barmode="group",
            text='Film Dibintangi',
            width=800,
            height=500
        )
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        fig.update_traces(marker=dict(color='#7E8EF1'))
        st.plotly_chart(fig, use_container_width=True)
    
    with tab1:
        director_counts = data_filt['director'].str.split(', ').explode().value_counts().reset_index()
        director_counts.columns = ['Director', 'Film diproduksi']

        top_director = director_counts.head(5)

        fig = px.bar(
            top_director, 
            x='Film diproduksi', 
            y='Director', 
            title='Top 5 Director berdasarkan jumlah film yang diproduksi',
            template="seaborn",
            barmode="group",
            text='Film diproduksi',
            width=800,
            height=500
        )
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        fig.update_traces(marker=dict(color='#7E8EF1'))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        rating_counts = data_filt['rating'].value_counts().reset_index()
        rating_counts.columns = ['Rating', 'Jumlah']
        
        top_rating = rating_counts
        fig = px.bar(
            top_rating, 
            x='Rating', 
            y='Jumlah', 
            title='Distribusi Flim Berdasarkan Rating ',
            template="seaborn",
            text='Jumlah',
            width=800,
            height=500
        )
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        fig.update_traces(marker=dict(color='#E49BFF'))
        st.plotly_chart(fig, use_container_width=True)

    with tab3: 
        fig = px.pie(
            data_filt["mov_type"].value_counts(),
            values=data_filt["mov_type"].value_counts().values,
            names=data_filt["mov_type"].value_counts().index,
            title="Perbandingan Jumlah Tipe Film",
        )
        fig.update_traces(
            textinfo="label+percent", textposition="inside", marker=dict(colors=px.colors.qualitative.Pastel)
        )
        fig.update_layout(showlegend=False, width= 900, height = 900)
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        # Calculate genre counts
        genre_counts = data_filt['listed_in'].str.split(', ').explode().value_counts().reset_index()
        genre_counts.columns = ['Genre', 'Count']
        
        # Get top 10 genres
        top_genre = genre_counts
        
        fig = px.pie(
            top_genre, 
            values='Count', 
            names='Genre', 
            title="Popularitas Genre",
            hole=0.3,
        )
        # Mengupdate layout untuk membagi legenda menjadi dua kolom dan mengatur ukuran chart
        fig.update_layout(
            showlegend=True, 
            legend=dict(
           orientation="h", 
            y=-0.9, 
            x=0.5, 
            xanchor="center", 
            yanchor="top",
            title="",
            font=dict(size=12),
            itemsizing="constant",
            itemwidth=70
        ),
            margin=dict(t=100, b=100),
            width=900,
            height=900
        )
        fig.update_traces(
            textinfo="label+percent", textposition="outside", marker=dict(colors=px.colors.qualitative.Pastel)
        )
        fig.update_layout(showlegend=True, width=900, height=900)
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        data_filt['release_year'] = data_filt['release_year'].astype(str)

        film_count_per_year = data_filt.groupby(['release_year', 'mov_type']).size().reset_index(name='count')
        film_count_per_year = film_count_per_year.sort_values(['release_year', 'mov_type'])

        fig = px.bar(
            film_count_per_year, 
            x='release_year', 
            y='count', 
            color='mov_type',
            title='Tren Tipe Film Pertahun',
            labels={
                'release_year': 'Tahun Rilis', 
                'count': 'Jumlah Film',
                'mov_type': 'Jenis Film'
            },
            width=900, 
            height=900,
        )    
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        data_filt['release_year'] = data_filt['release_year'].astype(str)

        film_count_per_year = data_filt.groupby(['release_year', 'rating']).size().reset_index(name='count')
        film_count_per_year = film_count_per_year.sort_values(['release_year', 'rating'])

        fig = px.bar(
            film_count_per_year, 
            x='release_year', 
            y='count', 
            color='rating',
            title='Tren rating pertahun',
            labels={
                'release_year': 'Tahun Rilis', 
                'count': 'Jumlah Film',
                'rating': 'rating film'
            },
            width=900, 
            height=900,
        )    
        st.plotly_chart(fig, use_container_width=True)


else:
    st.warning("Data tidak tersedia untuk analisis.")
