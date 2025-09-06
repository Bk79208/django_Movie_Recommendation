# import pickle
# from django.shortcuts import render
# import requests
# from .utils import recommend, recommend_by_genre



# def home(request):
#     return render(request, 'recommendation/home.html')

# def recommendations(request):
#     context = {}

#     if request.method == 'GET':
#         movie_title = request.GET.get('movie')
#         genre = request.GET.get('genre')

    

#         if movie_title:

#             error_shown = False
#             def fetch_poster(movie_id):
#                 global error_shown
#                 try:
#                     url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
#                     data = requests.get(url)
#                     data.raise_for_status()  # Raise HTTPError for bad responses (4xx and 5xx)
#                     data = data.json()
#                     poster_path = data['poster_path']
#                     full_path = f"https://image.tmdb.org/t/p/w500/{poster_path}"
#                     return full_path
#                 except requests.exceptions.ConnectionError:
#                     if not error_shown:
#                         print("No internet connection at present. Unable to fetch images.")
#                         error_shown = True  # Set the flag to True after showing the error
#                     return "https://via.placeholder.com/150"  # Return a placeholder image URL
#                 except requests.exceptions.RequestException as e:
#                     if not error_shown:
#                         print(f"An error occurred while fetching the images: {e}")
#                         error_shown = True  # Set the flag to True after showing the error
#                     return "https://via.placeholder.com/150"  # Return a placeholder image URL

#             movies = pickle.load(open('artifacts/movie_list.pkl','rb'))
#             similarity = pickle.load(open('artifacts/similarity.pkl','rb'))
#             # movie_genres = pickle.load(open('artifacts/genres_list.pkl','rb'))

#             def recommend(movie):
#                 index = movies[movies['title'] == movie].index[0]
#                 distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
#                 recommended_movie_names = []
#                 recommended_movie_posters = []
#                 # recommended_movie_tag = []
#                 recommended_movie_genres = []

#                 for i in distances[1:6]:
                    
#                     # fetch the movie poster
#                     movie_id = movies.iloc[i[0]].movie_id
#                     recommended_movie_names.append(movies.iloc[i[0]].title)
#                     recommended_movie_posters.append(fetch_poster(movie_id))
#                     recommended_movie_genres.append(movies.iloc[i[0]].genres)

#                 return recommended_movie_names,recommended_movie_posters,recommended_movie_genres

#             context['recommendations'] = recommend(movie_title)
#         elif genre:
#             context['recommendations'] = recommend_by_genre(genre)

#     return render(request, 'recommendation/recommendations.html', context)


import pickle
from django.shortcuts import render
import requests
import random
import pandas as pd

import pickle
from django.shortcuts import render
# from .models import Movie  # or import the relevant model for your movie data

    

def home(request):
    # Load the genres_list.pkl file
    with open('data/genres.pkl', 'rb') as file:
        genres_list = pickle.load(file)

    # with open('data/movie_list.pkl', 'rb') as file:
    #     movie_list = pd.read_pickle(file)
    # movies = pd.read_pickle('data/movie_list.pkl')

    movie_sort = movies = pd.read_pickle('data/movie_list.pkl')  # Replace with your movie fetching logic
    movie_list = sorted(movie_sort['title'])

    # selected_movie = request.GET.get('movie', None)

    # You can implement your recommendation logic here
    # if selected_movie:
    #     # Your recommendation logic for the selected movie
    #     pass

    # return render(request, 'recommendation/home.html', {'movie_list': movie_list})

    # Pass the genres_list to the context
    context= {
        'genres_list': genres_list,
        'movie_list': movie_list
    }
    
    return render(request, 'recommendation/home.html', context)




def recommendations(request):
    context = {}

    if request.method == 'GET':
        movie_title = request.GET.get('movie')
        genre = request.GET.get('genre')

        # Error handling for fetching posters
        error_shown = False

        def fetch_poster(movie_id):
            nonlocal error_shown
            try:
                url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
                response = requests.get(url)
                response.raise_for_status()  # Raise HTTPError for bad responses (4xx and 5xx)
                data = response.json()
                poster_path = data.get('poster_path')
                if poster_path:
                    return f"https://image.tmdb.org/t/p/w500/{poster_path}"
                return "https://via.placeholder.com/150"  # Placeholder if no poster
            except requests.exceptions.ConnectionError:
                if not error_shown:
                    print("No internet connection at present. Unable to fetch images.")
                    error_shown = True
                return "https://via.placeholder.com/150"  # Return a placeholder image URL
            except requests.exceptions.RequestException as e:
                if not error_shown:
                    print(f"An error occurred while fetching the images: {e}")
                    error_shown = True
                return "https://via.placeholder.com/150"  # Return a placeholder image URL

        # Load pre-trained models
        movies = pickle.load(open('data/movie_list.pkl', 'rb'))
        similarity = pickle.load(open('data/similarity.pkl', 'rb'))
        movies['genres'] = movies['genres'].apply(lambda x: x.replace(' ', ', '))
        

        def recommend(movie):
            try:
                index = movies[movies['title'] == movie].index[0]
            except IndexError:
                return []  # Return empty list if movie is not found

            distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
            recommendations = []

            for i in distances[1:6]:  # Top 5 recommendations
                movie_id = movies.iloc[i[0]].movie_id
                recommendations.append({
                    'name': movies.iloc[i[0]].title,
                    'poster': fetch_poster(movie_id),
                    'genre': movies.iloc[i[0]].genres
                })

            return recommendations

        def recommend_by_genre(genre_name):
            try:
                index = movies[movies['genres'] == genre_name].index[0]
            except IndexError:
                return []  # Return empty list if movie is not found

            distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
            recommendations = []

            for i in distances[1:6]:  # Top 5 recommendations
                movie_id = movies.iloc[i[0]].movie_id
                recommendations.append({
                    'name': movies.iloc[i[0]].title,
                    'poster': fetch_poster(movie_id),
                    'genre': movies.iloc[i[0]].genres
                })

            return recommendations
            # genre_movies = movies[movies['genres'].str.contains(genre_name, case=False, na=False)]
            # recommendations = []

            # for _, row in genre_movies.head(5).iterrows():  # Top 5 genre-based recommendations
            #     recommendations.append({
            #         'name': row.title,
            #         'poster': fetch_poster(row.movie_id),
            #         'genre': row.genres
            #     })

            # return recommendations

        # Determine recommendation type
        if movie_title:
            context['recommendations_movie'] = recommend(movie_title)
        elif genre:
            context['recommendations_genre'] = recommend_by_genre(genre)

    return render(request, 'recommendation/recommendations.html', context)
