from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from logic import SmartWakeController


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.controller = SmartWakeController()
        self.options_list = []

        self.root.title("SmartWake — Розумний будильник")
        self.root.geometry("420x460")

        tk.Label(root, text="Час засинання (ГГ:ХХ):").pack(pady=(10, 0))
        self.sleep_time_input = tk.Entry(root)
        self.sleep_time_input.insert(0, datetime.now().strftime("%H:%M"))
        self.sleep_time_input.pack()

        tk.Label(root, text="Час на засинання (хв):").pack(pady=(8, 0))
        self.fall_asleep_input = tk.Entry(root)
        self.fall_asleep_input.insert(0, "15")
        self.fall_asleep_input.pack()

        tk.Label(root, text="Часове вікно підйому (необов'язково, ГГ:ХХ):").pack(pady=(8, 0))
        win_frame = tk.Frame(root)
        win_frame.pack()
        self.window_start_input = tk.Entry(win_frame, width=8)
        self.window_start_input.pack(side="left", padx=4)
        tk.Label(win_frame, text="—").pack(side="left")
        self.window_end_input = tk.Entry(win_frame, width=8)
        self.window_end_input.pack(side="left", padx=4)

        tk.Button(root, text="Розрахувати", command=self.on_calculate_click).pack(pady=10)

        self.listbox = tk.Listbox(root, height=7, width=42)
        self.listbox.pack(pady=5)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="Встановити", width=14, command=self.on_activate_click).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Вимкнути", width=14, command=self.on_stop_alarm_click).pack(side="left", padx=5)

        self.status_label = tk.Label(root, text="Будильник не активний", fg="gray")
        self.status_label.pack(pady=5)

        self._tick()

    def display_options(self, options):
        self.options_list = options
        self.listbox.delete(0, tk.END)
        if not options:
            self.listbox.insert(tk.END, "У вказаному вікні варіантів немає.")
            return
        for opt in options:
            self.listbox.insert(tk.END, f"{opt.get_formatted_time()} ({opt.get_cycles_count()} цикл. сну)")

    def show_error(self, message):
        messagebox.showerror("Помилка", message)

    def show_alarm_alert(self):
        messagebox.showinfo("SmartWake", "Час прокидатися!")
        self.on_stop_alarm_click()

    def on_calculate_click(self):
        sleep_time = self.sleep_time_input.get()
        start = self.window_start_input.get().strip()
        end = self.window_end_input.get().strip()

        try:
            fall_asleep = int(self.fall_asleep_input.get().strip())
        except ValueError:
            self.show_error("Час на засинання має бути цілим числом.")
            return

        try:
            if start or end:
                options = self.controller.handle_window_calculation(sleep_time, start, end, fall_asleep)
            else:
                options = self.controller.handle_calculation(sleep_time, fall_asleep)
            self.display_options(options)
        except ValueError as e:
            self.show_error(str(e))

    def on_activate_click(self):
        sel = self.listbox.curselection()
        if not sel or not self.options_list:
            self.show_error("Оберіть варіант часу зі списку.")
            return
        chosen = self.options_list[sel[0]]
        self.controller.activate_alarm(chosen.wake_time_minutes)
        self.status_label.config(text=f"Будильник на {chosen.get_formatted_time()}", fg="green")

    def on_stop_alarm_click(self):
        self.controller.stop_alarm()
        self.status_label.config(text="Будильник вимкнено", fg="gray")

    def _tick(self):
        if self.controller.timer.check_system_time():
            self.controller.on_time_reached()
            self.show_alarm_alert()
        self.root.after(1000, self._tick)


if __name__ == "__main__":
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()
