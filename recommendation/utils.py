import pickle
import pandas as pd
import random
import requests
from.import views
# Load precomputed data
movies = pickle.load(open('../data/movie_list.pkl', 'rb'))
similarity = pickle.load(open('../data/similarity.pkl', 'rb'))
genres = pickle.load(open('../data/genres_list.pkl', 'rb'))

# Function to fetch poster
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return f"https://image.tmdb.org/t/p/w500/{data['poster_path']}"
    except:
        return "https://via.placeholder.com/150"  # Placeholder image

# Function to recommend movies
def recommend(movie_title):
    index = movies[movies['title'] == movie_title].index[0]
    distances = sorted(enumerate(similarity[index]), key=lambda x: x[1], reverse=True)
    recommendations = [
        {
            "title": movies.iloc[i[0]].title,
            "poster": fetch_poster(movies.iloc[i[0]].movie_id),
            "genres": movies.iloc[i[0]].genres,
        }
        for i in distances[1:6]
    ]
    return recommendations

# Function to recommend movies by genre
def recommend_by_genre(genre):
    index = movies[movies['genres'] == genre].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movie_names = []
    recommended_movie_posters = []
    # recommended_movie_tag = []
    recommended_movie_genres = []

    # for i in distances[1:6]:
    for i in random.sample(distances[1:20], 5):
        
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_posters.append(fetch_poster(movie_id))
        recommended_movie_names.append(movies.iloc[i[0]].title)
        # recommended_movie_tag.append(movies.iloc[i[0]].tags)
        recommended_movie_genres.append(movies.iloc[i[0]].genres)

    return recommended_movie_names,recommended_movie_posters,recommended_movie_genres
