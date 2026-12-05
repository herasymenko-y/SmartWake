from datetime import datetime

try:
    import winsound
except ImportError:
    winsound = None


class AlarmOption:
    def __init__(self, wake_time_minutes, cycles_count):
        self.wake_time_minutes = wake_time_minutes % 1440
        self.cycles_count = cycles_count

    def get_formatted_time(self):
        h = self.wake_time_minutes // 60
        m = self.wake_time_minutes % 60
        return f"{h:02d}:{m:02d}"

    def get_cycles_count(self):
        return self.cycles_count


class InputValidator:
    def validate_time_format(self, time_str):
        parts = time_str.strip().split(":")
        if len(parts) != 2 or not (parts[0].isdigit() and parts[1].isdigit()):
            return False
        h, m = int(parts[0]), int(parts[1])
        return 0 <= h <= 23 and 0 <= m <= 59

    def validate_fall_asleep_time(self, minutes):
        return isinstance(minutes, int) and 0 <= minutes <= 180

    def parse_to_minutes(self, time_str):
        h, m = map(int, time_str.strip().split(":"))
        return h * 60 + m


class SleepCalculator:
    def __init__(self):
        self.cycle_duration_min = 90
        self.default_fall_asleep_min = 15

    def calculate_wake_times(self, sleep_time_min, fall_asleep_min=None):
        if fall_asleep_min is None:
            fall_asleep_min = self.default_fall_asleep_min
        options = []
        for n in range(1, 7):
            t_wake = (sleep_time_min + fall_asleep_min + self.cycle_duration_min * n) % 1440
            options.append(AlarmOption(t_wake, n))
        return options

    def filter_by_window(self, options, min_time, max_time):
        result = []
        for opt in options:
            t = opt.wake_time_minutes
            if min_time <= max_time:
                if min_time <= t <= max_time:
                    result.append(opt)
            else:  # перехід через північ (напр. 23:00–02:00)
                if t >= min_time or t <= max_time:
                    result.append(opt)
        return result


class AlarmTimer:
    def __init__(self):
        self.target_time_minutes = None
        self.is_active = False

    def start(self, target_time_min):
        self.target_time_minutes = target_time_min
        self.is_active = True

    def stop(self):
        self.is_active = False
        self.target_time_minutes = None

    def check_system_time(self):
        if not self.is_active:
            return False
        now = datetime.now()
        return (now.hour * 60 + now.minute) == self.target_time_minutes


class SoundNotifier:
    def __init__(self):
        self.is_playing = False

    def play_signal(self):
        self.is_playing = True
        if winsound:
            winsound.Beep(1000, 400)
        else:
            print("\a", end="", flush=True)

    def stop_signal(self):
        self.is_playing = False


class SmartWakeController:
    def __init__(self):
        self.validator = InputValidator()
        self.calculator = SleepCalculator()
        self.timer = AlarmTimer()
        self.notifier = SoundNotifier()

    def handle_calculation(self, sleep_time, fall_asleep_min):
        if not self.validator.validate_time_format(sleep_time):
            raise ValueError("Невірний формат часу засинання (потрібно ГГ:ХХ).")
        if not self.validator.validate_fall_asleep_time(fall_asleep_min):
            raise ValueError("Час на засинання має бути від 0 до 180 хв.")
        sleep_min = self.validator.parse_to_minutes(sleep_time)
        return self.calculator.calculate_wake_times(sleep_min, fall_asleep_min)

    def handle_window_calculation(self, sleep_time, start, end, fall_asleep_min):
        if not (self.validator.validate_time_format(start) and self.validator.validate_time_format(end)):
            raise ValueError("Невірний формат часового вікна (потрібно ГГ:ХХ).")
        options = self.handle_calculation(sleep_time, fall_asleep_min)
        min_t = self.validator.parse_to_minutes(start)
        max_t = self.validator.parse_to_minutes(end)
        return self.calculator.filter_by_window(options, min_t, max_t)

    def activate_alarm(self, target_time_min):
        self.timer.start(target_time_min)

    def stop_alarm(self):
        self.notifier.stop_signal()
        self.timer.stop()

    def on_time_reached(self):
        self.timer.stop()
        self.notifier.play_signal()
