import customtkinter as ctk
from models.booking import list_bookings_for_user

# ================= THEME CONSTANTS (Matched to Admin Panel) =================
BG_COLOR = "#5D6D7E"      # Blueish Gray
CARD_COLOR = "#AEB6BF"    # Lighter gray for containers
HEADER_COLOR = "#1B4F72"  # Deep blue
TEXTBOX_BG = "#2C2C2C"    # Dark charcoal
BTN_COLOR = "#5D5FEF"     # Purple-Blue
TEXT_LIST = "#00FFC2"     # Neon cyan/green
ACCENT_RED = "#E91E63"    # For close/cancel

class MyBookingsWindow(ctk.CTkToplevel):
    def __init__(self, user):
        super().__init__()

        self.user = user
        self.title("SmartCampus • My Bookings")
        self.geometry("600x700")
        self.configure(fg_color=BG_COLOR)

        # Window focus and modality
        self.lift()
        self.focus_force()
        self.grab_set()
        self.attributes('-topmost', True)
        self.after(200, lambda: self.attributes('-topmost', False))

        # --- Header ---
        self.header_label = ctk.CTkLabel(
            self, text="MY RESERVATIONS", 
            fg_color=HEADER_COLOR, 
            text_color="white", 
            font=("Arial", 20, "bold"),
            height=50,
            corner_radius=0
        )
        self.header_label.pack(fill="x", pady=(0, 20))

        # --- Main Container ---
        self.scroll_container = ctk.CTkScrollableFrame(
            self, 
            fg_color="transparent",
            label_text="Active and Past Bookings",
            label_text_color="white"
        )
        self.scroll_container.pack(fill="both", expand=True, padx=20, pady=10)

        self.refresh()

        # --- Footer ---
        self.close_btn = ctk.CTkButton(
            self, text="Back to Dashboard", 
            command=self.destroy,
            fg_color=BTN_COLOR,
            hover_color="#4547D1",
            height=40,
            font=("Arial", 13, "bold")
        )
        self.close_btn.pack(pady=20)

    def create_booking_card(self, booking_data):
        """Creates a styled card for each booking entry."""
        # b = (id, resource_name, start, end, purpose, status)
        bid, name, start, end, purpose, status = booking_data

        card = ctk.CTkFrame(self.scroll_container, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color="#D5D8DC")
        card.pack(fill="x", pady=10, padx=5)

        # Title & ID
        title_frame = ctk.CTkFrame(card, fg_color="transparent")
        title_frame.pack(fill="x", padx=15, pady=(10, 5))

        ctk.CTkLabel(title_frame, text=name, font=("Arial", 16, "bold"), text_color=HEADER_COLOR).pack(side="left")
        ctk.CTkLabel(title_frame, text=f"ID: #{bid}", font=("Arial", 11), text_color="#555").pack(side="right")

        # Content Box (The Dark Theme Part)
        info_box = ctk.CTkFrame(card, fg_color=TEXTBOX_BG, corner_radius=8)
        info_box.pack(fill="x", padx=15, pady=5)

        details = f"📅 {start}  →  {end}\n📝 Purpose: {purpose}"
        ctk.CTkLabel(
            info_box, text=details, 
            text_color=TEXT_LIST, 
            font=("Arial", 12), 
            justify="left",
            padx=10, pady=10
        ).pack(anchor="w")

        # Status Badge
        status_color = "#1DB954" if status.lower() == "approved" else "#F39C12"
        if status.lower() == "rejected": status_color = ACCENT_RED

        status_label = ctk.CTkLabel(
            card, text=status.upper(), 
            text_color="white", 
            fg_color=status_color,
            font=("Arial", 10, "bold"),
            corner_radius=6,
            width=80
        )
        status_label.pack(side="right", padx=15, pady=(0, 10))

    def refresh(self):
        # Clear existing cards
        for widget in self.scroll_container.winfo_children():
            widget.destroy()

        bookings = list_bookings_for_user(self.user["id"])

        if not bookings:
            ctk.CTkLabel(
                self.scroll_container, 
                text="No bookings found.\nStart by requesting a resource!", 
                text_color="white",
                font=("Arial", 14)
            ).pack(pady=50)
            return

        for b in bookings:
            self.create_booking_card(b)