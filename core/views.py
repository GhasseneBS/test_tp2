from django.contrib.auth import authenticate, login
from django.http import JsonResponse
import json
from datetime import datetime

from core import models
from external_apis import mk2, ugc


PROVIDER_BOOKERS = {
    "mk2": lambda theater, payload: mk2.book_seat(
        theater_name=theater.name,
        movie_name=payload["movie_name"],
        date=payload["date"],
    ),
    "ugc": lambda theater, payload: ugc.book_seat(
        cinema_id=theater.id,
        film_title=payload["movie_name"],
        starts_at=payload["date"],
    ),
}


def _parse_json(request):
    try:
        return json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return None

def create_user(request):
    if request.method == "POST":
        data = _parse_json(request)
        if data is None:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        
        if not data.get("email"):
            return JsonResponse({"error": "Email required"}, status=400)

        
        # For authentification, using Django's built-in User
        user = models.User.objects.create_user(
            username=data['name'],
            email=data['email'],
            password=data['password']
        )
        user.save()
        
        # Creating our BookUser model, saving what we want to know on user
        book_user = models.BookUser(
            user=user,
            is_company=bool(data.get("is_company", False)),
        )
        book_user.save()

        return JsonResponse({
            "username": book_user.name,
            "email": book_user.email,
            "id": book_user.id,
            "is_company": book_user.is_company,
        }, status=201)


def get_user(request):
    user_id = request.GET.get('id')
    if not user_id:
        return JsonResponse({'error':'id required'}, status=400)
    try:
        user = models.BookUser.objects.get(pk=user_id)
        return JsonResponse({
            "username": user.name,
            "email": user.email,
            "id": user.id,
            "is_company": user.is_company,
        })
    except models.BookUser.DoesNotExist:
        return JsonResponse({'error':'not found'}, status=404)


def get_my_profile(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to see your profile"},
            status=403,
        )

    # For Django's built-in User to our BookUser
    user = request.user.bookuser

    return JsonResponse({
        "username": user.name,
        "email": user.email,
        "id": user.id,
        "is_company": user.is_company,
    })


def login_view(request):
    data = _parse_json(request)
    if data is None:
        return JsonResponse({"detail": "Invalid JSON"}, status=400)
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return JsonResponse(
            {"detail": "Username and password are required."}, status=400
        )

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        return JsonResponse({"message": "Login successful"})
    else:
        return JsonResponse({"detail": "Invalid credentials"}, status=401)


def book_movie(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to book a seat"},
            status=403,
        )

    if request.method == "POST":
        data = _parse_json(request)
        if data is None:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        theater_id = data.get("theater_id")
        if not theater_id:
            return JsonResponse({"error": "theater_id required"}, status=400)

        try:
            theater = models.Theater.objects.get(pk=theater_id)
        except models.Theater.DoesNotExist:
            return JsonResponse({"error": "theater not found"}, status=404)

        booker = PROVIDER_BOOKERS.get(theater.provider)
        if not booker:
            return JsonResponse({"error": "provider not supported"}, status=400)

        return JsonResponse(booker(theater, data))


def create_theater(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to create a theater"},
            status=403,
        )

    if not request.user.bookuser.is_company:
        return JsonResponse({"error": "Company account required"}, status=403)

    if request.method == "POST":
        data = _parse_json(request)
        if data is None:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        if not data.get("name") or not data.get("address"):
            return JsonResponse(
                {"error": "name and address required"}, status=400
            )

        theater = models.Theater.objects.create(
            name=data["name"],
            address=data["address"],
            owner=request.user.bookuser,
            provider=data.get("provider", "mk2"),
        )

        return JsonResponse(
            {
                "id": theater.id,
                "name": theater.name,
                "address": theater.address,
                "provider": theater.provider,
                "owner_id": theater.owner_id,
            },
            status=201,
        )


def get_theater(request):
    theater_id = request.GET.get("id")
    if not theater_id:
        return JsonResponse({"error": "id required"}, status=400)
    try:
        theater = models.Theater.objects.get(pk=theater_id)
    except models.Theater.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)

    return JsonResponse(
        {
            "id": theater.id,
            "name": theater.name,
            "address": theater.address,
            "provider": theater.provider,
            "owner_id": theater.owner_id,
        }
    )


def create_screening(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to create a screening"},
            status=403,
        )

    if not request.user.bookuser.is_company:
        return JsonResponse({"error": "Company account required"}, status=403)

    if request.method == "POST":
        data = _parse_json(request)
        if data is None:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        theater_id = data.get("theater_id")
        movie_title = data.get("movie_title")
        starts_at = data.get("starts_at")
        if not theater_id or not movie_title or not starts_at:
            return JsonResponse(
                {"error": "theater_id, movie_title, starts_at required"},
                status=400,
            )

        try:
            theater = models.Theater.objects.get(pk=theater_id)
        except models.Theater.DoesNotExist:
            return JsonResponse({"error": "theater not found"}, status=404)

        if theater.owner_id != request.user.bookuser.id:
            return JsonResponse({"error": "Not your theater"}, status=403)

        try:
            starts_at_dt = datetime.fromisoformat(starts_at)
        except ValueError:
            return JsonResponse({"error": "starts_at invalid"}, status=400)

        movie, _ = models.Movie.objects.get_or_create(title=movie_title)
        screening = models.Screening.objects.create(
            theater=theater,
            movie=movie,
            starts_at=starts_at_dt,
        )

        return JsonResponse(
            {
                "id": screening.id,
                "theater_id": theater.id,
                "movie_id": movie.id,
                "starts_at": screening.starts_at.isoformat(sep=" "),
            },
            status=201,
        )


def list_movies(request):
    movies = models.Movie.objects.all().order_by("title")
    return JsonResponse(
        {
            "movies": [
                {"id": movie.id, "title": movie.title} for movie in movies
            ]
        }
    )


def get_movie_showtimes(request):
    movie_id = request.GET.get("movie_id")
    if not movie_id:
        return JsonResponse({"error": "movie_id required"}, status=400)
    try:
        movie = models.Movie.objects.get(pk=movie_id)
    except models.Movie.DoesNotExist:
        return JsonResponse({"error": "movie not found"}, status=404)

    screenings = (
        models.Screening.objects.filter(movie=movie)
        .select_related("theater")
        .order_by("theater__name", "starts_at")
    )

    showtimes = {}
    for screening in screenings:
        theater = screening.theater
        entry = showtimes.setdefault(
            theater.id,
            {
                "theater_id": theater.id,
                "theater_name": theater.name,
                "address": theater.address,
                "times": [],
            },
        )
        entry["times"].append(screening.starts_at.isoformat(sep=" "))

    return JsonResponse(
        {
            "movie": {"id": movie.id, "title": movie.title},
            "showtimes": list(showtimes.values()),
        }
    )
