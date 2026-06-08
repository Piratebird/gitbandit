from datetime import date, datetime, timedelta


DATE_FORMATS = (
    # might add more formats later, but these should cover most common user inputs
    # examples :
    # 12/Jan/2023 ...etc
    
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%Y-%m-%d",
)


def parse_user_date(value):
    """Parse supported user date input into a date object."""
    value = value.strip()
    if not value:
        # incase the user hits enter without typing jackshit
        raise ValueError("Date cannot be empty.")

    for date_format in DATE_FORMATS:
        try:
            # Try parsing the date with the current format
            return datetime.strptime(value, date_format).date()
        except ValueError:
            pass

    raise ValueError(
        # if we get here means the user input didn't match any of the supported formats
        "Use D-M-YYYY, DD-MM-YYYY, D/M/YYYY, DD/MM/YYYY, or YYYY-MM-DD."
    )


def iter_dates_inclusive(start_date, end_date):
    """Yield dates from start_date through end_date."""
    if not isinstance(start_date, date) or not isinstance(end_date, date):
        raise TypeError("start_date and end_date must be date objects.")
    if start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    # Start iterating from the start_date and yield each date until we reach end_date
    current_date = start_date
    while current_date <= end_date:
        # yield is better than appending to a list since it'd be faster than returning the whole shongobongo at once
        yield current_date
        
        # increment the current_date by one day for the next iteration
        current_date += timedelta(days=1)
