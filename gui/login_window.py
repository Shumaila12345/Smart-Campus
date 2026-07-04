import customtkinter as ctk
from tkinter import messagebox
from models.user import authenticate, create_user
from .signup_window import SignupWindow
# ================= MODERN THEME CONSTANTS =================
BG_COLOR = "#1A1A1A"      # Deep Dark Background
ENTRY_BG = "#2C2C2C"      # Darker inputs
ACCENT_BLUE = "#3B82F6"   # Primary Blue
ACCENT_TEAL = "#0D9488"   # Secondary Teal/Signup
TEXT_COLOR = "#FFFFFF"    # Pure White
BORDER_COLOR = "#404040"  # Subtle borders

ctk.set_appearance_mode("dark")

class LoginWindow(ctk.CTk):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self.title("SmartCampus - Login")
        self.geometry("400x420")
        self.configure(fg_color=BG_COLOR)
        self._build_ui()

    def _build_ui(self):
        # Logo or Title Section
        ctk.CTkLabel(
            self, text="SmartCampus", 
            font=("Inter", 28, "bold"), 
            text_color=ACCENT_BLUE
        ).pack(pady=(30, 5))
        
        ctk.CTkLabel(
            self, text="Please enter your credentials", 
            font=("Inter", 13), 
            text_color="#888888"
        ).pack(pady=(0, 20))

        # Input Fields
        self.username_entry = ctk.CTkEntry(
            self, placeholder_text="Username",
            height=45, corner_radius=8, border_width=1,
            fg_color=ENTRY_BG, border_color=BORDER_COLOR,
            text_color=TEXT_COLOR
        )
        self.username_entry.pack(pady=10, padx=40, fill="x")

        self.password_entry = ctk.CTkEntry(
            self, placeholder_text="Password", show="*",
            height=45, corner_radius=8, border_width=1,
            fg_color=ENTRY_BG, border_color=BORDER_COLOR,
            text_color=TEXT_COLOR
        )
        self.password_entry.pack(pady=10, padx=40, fill="x")

        # Role Selection
        self.role_var = ctk.StringVar(value="student")
        self.role_select = ctk.CTkOptionMenu(
            self, values=["admin", "teacher", "student"], 
            variable=self.role_var,
            fg_color=ENTRY_BG, button_color=ACCENT_BLUE,
            button_hover_color="#2563EB", corner_radius=8,
            height=35, width=150
        )
        self.role_select.pack(pady=20)

        # Button Frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=10, padx=40, fill="x")

        self.login_btn = ctk.CTkButton(
            btn_frame, text="Login", 
            command=self.login,
            fg_color=ACCENT_BLUE, hover_color="#2563EB",
            height=40, corner_radius=8, font=("Inter", 14, "bold")
        )
        self.login_btn.grid(row=0, column=0, padx=5, sticky="ew")

        self.signup_btn = ctk.CTkButton(
            btn_frame, text="Signup", 
            command=self.signup,
            fg_color="transparent", border_width=1, 
            border_color=ACCENT_TEAL, text_color=ACCENT_TEAL,
            hover_color="#134E4A",
            height=40, corner_radius=8, font=("Inter", 14, "bold")
        )
        self.signup_btn.grid(row=0, column=1, padx=5, sticky="ew")
        
        btn_frame.grid_columnconfigure((0, 1), weight=1)

    # -------------------------------------------------
    # LOGIC FUNCTIONS (Unchanged Logic)
    # -------------------------------------------------
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if username == "" or password == "":
            messagebox.showerror("Error", "Username and Password are required!")
            return

        ok, user = authenticate(username, password)
        if ok:
            messagebox.showinfo("Success", f"Logged in as {user['role']}")
            self.destroy()
            self.on_success(user)
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def signup(self):
        # Open the new professional signup window
        SignupWindow()