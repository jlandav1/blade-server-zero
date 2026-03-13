class HelperClass:
    # Time conversion constants
    SECONDS_PER_MINUTE = 60
    MINUTES_PER_HOUR = 60
    HOURS_PER_DAY = 24
    DAYS_PER_WEEK = 7
    WEEKS_PER_YEAR = 52
    DAYS_PER_YEAR = 365

    @staticmethod
    def seconds_to_minutes(*seconds: int) -> list[float]:
        return [s / HelperClass.SECONDS_PER_MINUTE for s in seconds]

    @staticmethod
    def minutes_to_hours(*minutes: int) -> list[float]:
        return [m / HelperClass.MINUTES_PER_HOUR for m in minutes]

    @staticmethod
    def hours_to_days(*hours: int) -> list[float]:
        return [h / HelperClass.HOURS_PER_DAY for h in hours]

    @staticmethod
    def days_to_weeks(*days: int) -> list[float]:
        return [d / HelperClass.DAYS_PER_WEEK for d in days]

    @staticmethod
    def weeks_to_years(*weeks: int) -> list[float]:
        return [w / HelperClass.WEEKS_PER_YEAR for w in weeks]

    @staticmethod
    def days_to_years(*days: int) -> list[float]:
        return [d / HelperClass.DAYS_PER_YEAR for d in days]
    