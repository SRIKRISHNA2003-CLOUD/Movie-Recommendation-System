import streamlit as st
import pickle
import pandas as pd
import os
import gdown
# Load movie data
movies_dict = pickle.load(open('movies_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

# Load similarity matrix
FILE_URL = "https://drive.google.com/uc?id=1Zn1L5d3jWRZdSUDl9dRKJL8UjO0462q5"

if not os.path.exists("similarity.pkl"):
    gdown.download(
        url=FILE_URL,
        output="similarity.pkl",
        quiet=False
    )

similarity = pickle.load(open("similarity.pkl", "rb"))

import requests

API_KEY = st.secrets["API_KEY"]

@st.cache_data
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
    data = requests.get(url).json()

    poster_path = data.get('poster_path')

    if poster_path:
        return "https://image.tmdb.org/t/p/w500" + poster_path
    else:
        return None

from concurrent.futures import ThreadPoolExecutor

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        key=lambda x: x[1],
        reverse=True
    )[1:6]

    movie_names = []
    movie_ids = []

    for i in movies_list:
        movie_names.append(movies.iloc[i[0]].title)
        movie_ids.append(movies.iloc[i[0]].movie_id)

    with ThreadPoolExecutor() as executor:
        posters = list(executor.map(fetch_poster, movie_ids))

    return movie_names, posters
# Recommendation function



# Streamlit UI
st.title("🎬 Movie Recommendation System")

selected_movie_name = st.selectbox(
    "Select a movie",
    movies['title'].values
)
if st.button("Recommend"):
    movie_names, movie_posters = recommend(selected_movie_name)

    cols = st.columns(5)

    for i in range(5):
        with cols[i]:
            st.text(movie_names[i])
            st.image(movie_posters[i])

