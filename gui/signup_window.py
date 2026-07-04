import customtkinter as ctk
from tkinter import messagebox
from models.user import create_user

# --- Shared Constants ---
BG_COLOR = "#1A1A1A"
ENTRY_BG = "#2C2C2C"
ACCENT_BLUE = "#3B82F6"
TEXT_COLOR = "#FFFFFF"
BORDER_COLOR = "#404040"

class SignupWindow(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        self.title("SmartCampus - Create Account")
        self.geometry("400x500") # Slightly taller for email field
        self.configure(fg_color=BG_COLOR)
        self.attributes("-topmost", True) # Keep it in front
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="Create Account", font=("Inter", 24, "bold"), text_color=ACCENT_BLUE).pack(pady=(30, 20))

        # Input Fields
        self.username_entry = self.make_entry("Username")
        self.email_entry = self.make_entry("University Email (e.g. name@campus.edu)")
        self.password_entry = self.make_entry("Password", is_password=True)

        # Role Selection
        self.role_var = ctk.StringVar(value="student")
        self.role_select = ctk.CTkOptionMenu(
            self, values=["student", "teacher"], # Admins usually aren't self-signed
            variable=self.role_var, fg_color=ENTRY_BG, button_color=ACCENT_BLUE
        )
        self.role_select.pack(pady=20)

        self.create_btn = ctk.CTkButton(
            self, text="Register Now", command=self.register,
            fg_color=ACCENT_BLUE, height=45, corner_radius=8, font=("Inter", 14, "bold")
        )
        self.create_btn.pack(pady=20, padx=40, fill="x")

    def make_entry(self, placeholder, is_password=False):
        entry = ctk.CTkEntry(
            self, placeholder_text=placeholder, show="*" if is_password else "",
            height=45, corner_radius=8, border_width=1,
            fg_color=ENTRY_BG, border_color=BORDER_COLOR, text_color=TEXT_COLOR
        )
        entry.pack(pady=10, padx=40, fill="x")
        return entry

    def register(self):
        user = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        pwd = self.password_entry.get().strip()
        role = self.role_var.get()

        if not user or not email or not pwd:
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if "@" not in email:
            messagebox.showerror("Error", "Please enter a valid email address!")
            return

        ok, msg = create_user(user, pwd, role, email)
        if ok:
            messagebox.showinfo("Success", "Account created! You can now login.")
            self.destroy() # Close the signup window
        else:
            messagebox.showerror("Error", msg)