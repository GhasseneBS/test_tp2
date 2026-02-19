import pytest

from core.tests.fixtures import user_company


@pytest.mark.django_db
def test_list_movies_and_showtimes(user_company, client):
    # Given
    theater_payload = {
        "name": "MK2 Gambetta",
        "address": "4 place Gambetta, Paris",
        "provider": "mk2",
    }
    response = user_company.client.post(
        "/core/theater/create/", theater_payload, content_type="application/json"
    )
    theater_id = response.json()["id"]

    screening_payload = {
        "theater_id": theater_id,
        "movie_title": "Big Fight!",
        "starts_at": "2026-12-31 22:00:00",
    }
    response = user_company.client.post(
        "/core/screening/create/", screening_payload, content_type="application/json"
    )
    movie_id = response.json()["movie_id"]

    # When
    response = client.get("/core/movie/list/")

    # Then
    assert response.status_code == 200
    movies = response.json()["movies"]
    assert any(movie["id"] == movie_id for movie in movies)

    response = client.get(f"/core/movie/showtimes/?movie_id={movie_id}")
    assert response.status_code == 200
    showtimes = response.json()["showtimes"]
    assert showtimes[0]["theater_id"] == theater_id
    assert "2026-12-31 22:00:00" in showtimes[0]["times"]
