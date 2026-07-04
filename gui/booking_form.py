import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from models.resource import list_resources, search_resources
from models.booking import create_booking

# ================= EXACT IMAGE THEME =================
BG_COLOR = "#5D6D7E"      # Blueish Gray
CARD_COLOR = "#AEB6BF"    # Lighter gray
HEADER_COLOR = "#1B4F72"  # Deep blue
TEXTBOX_BG = "#2C2C2C"    # Dark charcoal
BTN_COLOR = "#5D5FEF"     # Purple-Blue
TEXT_LIST = "#00FFC2"     # Neon cyan
ENTRY_BG = "#2C2C2C"      # Matching inputs

class BookingForm(ctk.CTkToplevel):
    def __init__(self, user):
        super().__init__()

        self.user = user
        self.title("SmartCampus • Request Booking")
        self.geometry("600x750")
        self.configure(fg_color=BG_COLOR)

        # Initialize variables before building UI
        self.resource_map = {} 
        
        self.build_ui()

        # Window management
        self.lift()
        self.focus_force()
        self.grab_set()

    def build_ui(self):
        # Header
        header = ctk.CTkLabel(
            self, text="CREATE BOOKING REQUEST", 
            fg_color=HEADER_COLOR, text_color="white",
            font=("Arial", 20, "bold"), height=60
        )
        header.pack(fill="x", pady=(0, 20))

        # ================= SEARCH & FILTER =================
        search_frame = ctk.CTkFrame(self, fg_color=CARD_COLOR, corner_radius=15)
        search_frame.pack(pady=10, padx=20, fill="x")

        self.search_entry = ctk.CTkEntry(
            search_frame, placeholder_text="Search resource name...",
            fg_color=ENTRY_BG, border_width=0, text_color="white",
            height=35
        )
        self.search_entry.grid(row=0, column=0, padx=10, pady=15, sticky="ew")

        self.type_filter = ctk.CTkOptionMenu(
            search_frame, values=["", "room", "lab", "equipment"],
            fg_color="#2E4053", button_color="#1B2631", width=120
        )
        self.type_filter.grid(row=0, column=1, padx=5, pady=15)

        ctk.CTkButton(
            search_frame, text="Search", command=self.search_action,
            fg_color=BTN_COLOR, width=90, font=("Arial", 12, "bold")
        ).grid(row=0, column=2, padx=10, pady=15)

        search_frame.grid_columnconfigure(0, weight=1)

        # ================= RESOURCE LIST BOX =================
        self.resource_display = ctk.CTkTextbox(
            self, height=180, fg_color=TEXTBOX_BG, 
            text_color=TEXT_LIST, font=("Arial", 13, "bold"),
            border_width=2, border_color="#D5D8DC"
        )
        self.resource_display.pack(pady=10, padx=20, fill="x")

        # ================= SELECTION & INPUTS =================
        input_container = ctk.CTkFrame(self, fg_color="transparent")
        input_container.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(input_container, text="Confirm Selection:", text_color="white", font=("Arial", 12, "bold")).pack(anchor="w")
        
        # FIXED: Removed 'fill' from the constructor and moved to .pack()
        self.resource_select = ctk.CTkOptionMenu(
            input_container, 
            values=["No resources"], 
            fg_color="#2E4053", 
            button_color="#1B2631"
        )
        self.resource_select.pack(pady=(5, 15), fill="x")

        # Load initial data
        self.load_resources()

        # Form Fields
        self.start_entry = self.styled_field(input_container, "Start Time (YYYY-MM-DD HH:MM)")
        self.end_entry = self.styled_field(input_container, "End Time (YYYY-MM-DD HH:MM)")
        self.purpose_entry = self.styled_field(input_container, "Purpose (e.g. Exam Study)")

        # Submit
        ctk.CTkButton(
            self, text="SUBMIT REQUEST", command=self.submit_request,
            fg_color=BTN_COLOR, hover_color="#4547D1",
            height=50, font=("Arial", 15, "bold")
        ).pack(pady=25)

    def styled_field(self, parent, placeholder):
        field = ctk.CTkEntry(
            parent, placeholder_text=placeholder,
            fg_color=ENTRY_BG, border_width=0, text_color="white",
            height=40, corner_radius=8
        )
        field.pack(pady=8, fill="x")
        return field

    def load_resources(self):
        resources = list_resources()
        self.update_ui_content(resources)

    def search_action(self):
        keyword = self.search_entry.get().strip()
        rtype = self.type_filter.get().strip()
        resources = search_resources(keyword, rtype)
        self.update_ui_content(resources)

    def update_ui_content(self, resources):
        self.resource_map = {f"{r[1]} ({r[2]})": r[0] for r in resources}
        self.resource_display.configure(state="normal")
        self.resource_display.delete("1.0", "end")
        
        text = ""
        for r in resources:
            text += f"ID: {r[0]} | {r[1].upper()} | Cap: {r[3]} | Loc: {r[4]}\n"
        
        self.resource_display.insert("end", text if text else "No matching resources found.")
        self.resource_display.configure(state="disabled")

        new_values = list(self.resource_map.keys())
        # Safety check to ensure widget exists
        if hasattr(self, 'resource_select'):
            self.resource_select.configure(values=new_values if new_values else ["None found"])
            if new_values: 
                self.resource_select.set(new_values[0])
            else:
                self.resource_select.set("None found")

    def submit_request(self):
        if not self.resource_map or self.resource_select.get() == "None found":
            messagebox.showerror("Error", "Please select a valid resource.")
            return

        res_name = self.resource_select.get()
        res_id = self.resource_map[res_name]
        start, end, purpose = self.start_entry.get(), self.end_entry.get(), self.purpose_entry.get()

        try:
            datetime.strptime(start, "%Y-%m-%d %H:%M")
            datetime.strptime(end, "%Y-%m-%d %H:%M")
        except:
            messagebox.showerror("Format Error", "Use: YYYY-MM-DD HH:MM")
            return

        create_booking(user_id=self.user["id"], resource_id=res_id, start_iso=start, end_iso=end, purpose=purpose)
        messagebox.showinfo("Success", "Your request is now pending admin approval!")
        self.destroy()