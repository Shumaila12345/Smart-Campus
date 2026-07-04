from database.db_setup import init_db
from gui.login_window import LoginWindow
import customtkinter as ctk

from gui.admin_panel import AdminPanel
from gui.booking_form import BookingForm
from gui.my_bookings import MyBookingsWindow


def on_success(user):
    role = user["role"]

    # ============================
    # ADMIN DASHBOARD
    # ============================
    if role == "admin":
        panel = AdminPanel(user, on_success)
        panel.mainloop()

    else:
        # ============================
        # STUDENT / TEACHER DASHBOARD
        # ============================
        window = ctk.CTk()
        window.title(f"{role.capitalize()} Dashboard")
        window.geometry("400x350")

        ctk.CTkLabel(
            window,
            text=f"Welcome, {role}!",
            font=("Arial", 20)
        ).pack(pady=20)

        # ---------------------------
        # Request Booking Button
        # ---------------------------
        def open_booking():
            BookingForm(user)

        ctk.CTkButton(
            window,
            text="Request Booking",
            command=open_booking
        ).pack(pady=10)

        # ---------------------------
        # View My Bookings Button
        # ---------------------------
        def open_my_bookings():
            MyBookingsWindow(user)

        ctk.CTkButton(
            window,
            text="View My Bookings",
            command=open_my_bookings
        ).pack(pady=10)

        # ---------------------------
        # Logout Button
        # ---------------------------
        def logout():
            window.destroy()
            app = LoginWindow(on_success)
            app.mainloop()

        ctk.CTkButton(
            window,
            text="Logout",
            fg_color="red",
            command=logout
        ).pack(pady=20)

        window.mainloop()


# =====================================================
# MAIN PROGRAM START
# =====================================================
if __name__ == "__main__":
    init_db()
    app = LoginWindow(on_success)
    app.mainloop()
