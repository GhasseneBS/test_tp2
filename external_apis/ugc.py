def book_seat(cinema_id, film_title, starts_at):
    """Faking an API to book a seat at a UGC theater"""
    return {
        "success": True,
        "cinema_id": cinema_id,
        "film_title": film_title,
        "starts_at": starts_at,
    }
