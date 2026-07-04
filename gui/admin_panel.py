import customtkinter as ctk
import matplotlib.pyplot as plt
from tkinter import messagebox
from notifier import send_status_email  # Ensure this file exists in your main folder

from models.resource import add_resource, list_resources
from models.booking import (
    list_pending_bookings, update_booking_status,
    get_booking_details, check_conflict, get_resource_schedule
)
from models.equipment import add_equipment, list_equipment
from models.reports import (
    booking_status_summary,
    resource_usage_report,
    equipment_status_report
)

# ================= EXACT IMAGE THEME =================
BG_COLOR = "#5D6D7E"      
CARD_COLOR = "#AEB6BF"    
HEADER_COLOR = "#1B4F72"  
TEXTBOX_BG = "#2C2C2C"    
BTN_COLOR = "#5D5FEF"     
ACCENT_GREEN = "#1DB954"  
ACCENT_RED = "#E91E63"    
TEXT_LIST = "#00FFC2"     

class StyledMessagebox(ctk.CTkToplevel):
    def __init__(self, title, message, is_error=False):
        super().__init__()
        self.title(title)
        self.geometry("400x250")
        self.configure(fg_color=BG_COLOR)
        self.attributes("-topmost", True)

        color = ACCENT_RED if is_error else HEADER_COLOR
        header = ctk.CTkLabel(self, text=title.upper(), fg_color=color, 
                              text_color="white", font=("Arial", 16, "bold"), height=40)
        header.pack(fill="x", pady=(0, 20))

        msg_label = ctk.CTkLabel(self, text=message, text_color="white", 
                                 font=("Arial", 13), wraplength=350)
        msg_label.pack(expand=True, padx=20)

        btn = ctk.CTkButton(self, text="OK", command=self.destroy, 
                             fg_color=BTN_COLOR, width=100, height=35)
        btn.pack(pady=20)

class AdminPanel(ctk.CTk):
    def __init__(self, user, on_success):
        super().__init__()
        self.user = user
        self.on_success = on_success

        self.title("SmartCampus • Admin Dashboard")
        self.geometry("1400x850")
        self.configure(fg_color=BG_COLOR)

        self.container = ctk.CTkScrollableFrame(self, fg_color=BG_COLOR)
        self.container.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.build_ui()

    # ================= UI BUILDERS =================
    def build_ui(self):
        self.container.grid_columnconfigure((0, 1, 2), weight=1)
        self.left_panel()
        self.middle_panel()
        self.right_panel()

    def create_section(self, column, row, title):
        frame = ctk.CTkFrame(self.container, fg_color=CARD_COLOR, corner_radius=15, border_width=2, border_color="#D5D8DC")
        frame.grid(row=row, column=column, sticky="nsew", padx=15, pady=15)
        header = ctk.CTkLabel(frame, text=title, fg_color=HEADER_COLOR, text_color="white", 
                              font=("Arial", 18, "bold"), corner_radius=10, height=45)
        header.pack(fill="x", padx=10, pady=(10, 5))
        return frame

    def styled_entry(self, parent, placeholder):
        return ctk.CTkEntry(parent, placeholder_text=placeholder, height=35, corner_radius=8, 
                            border_width=0, fg_color=TEXTBOX_BG, text_color="white")

    def left_panel(self):
        res_sec = self.create_section(0, 0, "Resources")
        self.name_entry = self.styled_entry(res_sec, "Resource Name")
        self.type_entry = self.styled_entry(res_sec, "Type (room / lab)")
        self.capacity_entry = self.styled_entry(res_sec, "Capacity")
        self.location_entry = self.styled_entry(res_sec, "Location")

        for e in [self.name_entry, self.type_entry, self.capacity_entry, self.location_entry]:
            e.pack(fill="x", padx=20, pady=5)

        ctk.CTkButton(res_sec, text="Add Resource", command=self.add_resource_action, fg_color=BTN_COLOR).pack(pady=10)
        self.resource_box = ctk.CTkTextbox(res_sec, height=150, fg_color=TEXTBOX_BG, text_color=TEXT_LIST)
        self.resource_box.pack(fill="both", padx=20, pady=10)
        self.refresh_resources()

        eq_sec = self.create_section(0, 1, "Equipment")
        self.eq_name_entry = self.styled_entry(eq_sec, "Equipment Name")
        self.eq_name_entry.pack(fill="x", padx=20, pady=5)
        self.eq_category_menu = ctk.CTkOptionMenu(eq_sec, values=["Electronics", "Lab Kit", "Furniture", "AV Equipment"], 
                                                  fg_color="#2E4053", button_color="#1B2631")
        self.eq_category_menu.pack(fill="x", padx=20, pady=5)
        ctk.CTkButton(eq_sec, text="Add Equipment", command=self.add_equipment_action, fg_color=BTN_COLOR).pack(pady=10)
        self.equipment_box = ctk.CTkTextbox(eq_sec, height=150, fg_color=TEXTBOX_BG, text_color=TEXT_LIST)
        self.equipment_box.pack(fill="both", padx=20, pady=10)
        self.refresh_equipment()

    def middle_panel(self):
        book_sec = self.create_section(1, 0, "Booking Requests")
        self.pending_box = ctk.CTkTextbox(book_sec, height=180, fg_color=TEXTBOX_BG, text_color=TEXT_LIST)
        self.pending_box.pack(fill="x", padx=20, pady=10)
        self.refresh_pending()

        self.booking_id_entry = self.styled_entry(book_sec, "Booking ID")
        self.booking_id_entry.pack(padx=20, pady=5)

        btn_f = ctk.CTkFrame(book_sec, fg_color="transparent")
        btn_f.pack(pady=10)
        ctk.CTkButton(btn_f, text="Approve", command=self.approve_action, fg_color=ACCENT_GREEN, text_color="black").grid(row=0, column=0, padx=5)
        ctk.CTkButton(btn_f, text="Reject", command=self.reject_action, fg_color=ACCENT_RED).grid(row=0, column=1, padx=5)

        time_sec = self.create_section(1, 1, "Timetable")
        self.schedule_map = {f"{r[1]} ({r[2]})": r[0] for r in list_resources() if r[2] in ("room", "lab")}
        self.schedule_menu = ctk.CTkOptionMenu(time_sec, values=list(self.schedule_map.keys()) or ["No rooms"], fg_color="#2E4053")
        self.schedule_menu.pack(padx=20, pady=10)
        ctk.CTkButton(time_sec, text="View Schedule", command=self.view_schedule_action, fg_color=BTN_COLOR).pack()
        self.schedule_box = ctk.CTkTextbox(time_sec, height=150, fg_color=TEXTBOX_BG, text_color=TEXT_LIST)
        self.schedule_box.pack(fill="both", padx=20, pady=10)

    def right_panel(self):
        rep_sec = self.create_section(2, 0, "Reports & Analytics")
        btns = ["Booking Status Report", "Resource Usage Report", "Equipment Status Report", 
                "Booking Status Pie Chart", "Resource Usage Bar Chart", "Equipment Status Pie Chart"]
        cmds = [self.show_booking_report, self.show_resource_report, self.show_equipment_report,
                self.show_booking_pie_chart, self.show_resource_bar_chart, self.show_equipment_pie_chart]
        for t, c in zip(btns, cmds):
            ctk.CTkButton(rep_sec, text=t, command=c, fg_color=BTN_COLOR, height=35).pack(fill="x", padx=20, pady=3)
        self.report_box = ctk.CTkTextbox(rep_sec, height=150, fg_color=TEXTBOX_BG, text_color=TEXT_LIST)
        self.report_box.pack(fill="both", padx=20, pady=10)
        ctk.CTkButton(rep_sec, text="Logout", command=self.logout_action, fg_color=ACCENT_RED).pack(pady=20)

    # ================= LOGIC FUNCTIONS =================
    def add_resource_action(self):
        add_resource(self.name_entry.get(), self.type_entry.get(), self.capacity_entry.get(), self.location_entry.get())
        self.refresh_resources()

    def refresh_resources(self):
        self.resource_box.delete("1.0", "end")
        for r in list_resources():
            self.resource_box.insert("end", f"• {r[1]} ({r[2]})\n")

    def refresh_pending(self):
        self.pending_box.delete("1.0", "end")
        for p in list_pending_bookings():
            self.pending_box.insert("end", f"ID {p[0]} | {p[2]} | {p[3]}\n")

    def approve_action(self):
        bid = self.booking_id_entry.get().strip()
        if bid.isdigit():
            b = get_booking_details(int(bid))
            if b:
                # --- CONFLICT CHECK ---
                if check_conflict(b["resource_id"], b["start"], b["end"]):
                    # 1. Update status to rejected in DB because of conflict
                    update_booking_status(int(bid), "rejected")
                    
                    # 2. Notify the user via email about the rejection
                    if b['user_email']:
                        send_status_email(
                            b['user_email'], 
                            "Rejected (Schedule Conflict)", 
                            bid, 
                            b['resource_name'], 
                            f"{b['start']} to {b['end']}"
                        )
                    
                    self.refresh_pending()
                    StyledMessagebox("Conflict Handled", 
                                     "This slot was taken. Booking has been automatically REJECTED and student notified.", 
                                     is_error=True)
                
                # --- NO CONFLICT: PROCEED TO APPROVE ---
                else:
                    update_booking_status(int(bid), "approved")
                    
                    if b['user_email']:
                        send_status_email(
                            b['user_email'], 
                            "Approved", 
                            bid, 
                            b['resource_name'], 
                            f"{b['start']} to {b['end']}"
                        )
                    
                    self.refresh_pending()
                    self.booking_id_entry.delete(0, 'end')
                    StyledMessagebox("Success", f"Approved and Email Sent to {b['user_email']}")
            else:
                StyledMessagebox("Error", "Booking ID not found.", is_error=True)

    def reject_action(self):
        bid = self.booking_id_entry.get().strip()
        
        # 1. Basic validation
        if not bid.isdigit():
            StyledMessagebox("Input Error", "Please enter a valid numeric Booking ID.", is_error=True)
            return

        # 2. Get details before updating
        b = get_booking_details(int(bid))
        
        if b:
            # 3. Update the database
            update_booking_status(int(bid), "rejected")
            
            # 4. Send the rejection email
            if b['user_email']:
                send_status_email(
                    b['user_email'], 
                    "Rejected", 
                    bid, 
                    b['resource_name'], 
                    f"{b['start']} to {b['end']}"
                )
            
            # 5. UI Feedback
            self.refresh_pending()
            self.booking_id_entry.delete(0, 'end') # Clear the input box
            StyledMessagebox("Rejected", f"Booking ID {bid} has been rejected and student notified.")
        else:
            StyledMessagebox("Not Found", f"No booking found with ID {bid}.", is_error=True)
    def add_equipment_action(self):
        add_equipment(self.eq_name_entry.get(), self.eq_category_menu.get())
        self.refresh_equipment()

    def refresh_equipment(self):
        self.equipment_box.delete("1.0", "end")
        for e in list_equipment():
            self.equipment_box.insert("end", f"• {e[1]} | {e[2]} | {e[3]}\n")

    def view_schedule_action(self):
        rid = self.schedule_map.get(self.schedule_menu.get())
        if rid:
            self.schedule_box.delete("1.0", "end")
            for s in get_resource_schedule(rid):
                self.schedule_box.insert("end", f"{s[1]} | {s[2]} → {s[3]}\n")

    def show_booking_report(self):
        self.report_box.delete("1.0", "end")
        for s, c in booking_status_summary(): self.report_box.insert("end", f"{s}: {c}\n")

    def show_resource_report(self):
        self.report_box.delete("1.0", "end")
        for n, t, c in resource_usage_report(): self.report_box.insert("end", f"{n} ({t}) → {c}\n")

    def show_equipment_report(self):
        self.report_box.delete("1.0", "end")
        for s, c in equipment_status_report(): self.report_box.insert("end", f"{s}: {c}\n")

    def show_booking_pie_chart(self):
        l, s = zip(*booking_status_summary()); plt.pie(s, labels=l, autopct="%1.1f%%"); plt.show()

    def show_resource_bar_chart(self):
        d = resource_usage_report(); plt.bar([x[0] for x in d], [x[2] for x in d]); plt.xticks(rotation=45); plt.show()

    def show_equipment_pie_chart(self):
        l, s = zip(*equipment_status_report()); plt.pie(s, labels=l, autopct="%1.1f%%"); plt.show()

    def logout_action(self):
        self.destroy()
        from gui.login_window import LoginWindow
        LoginWindow(self.on_success).mainloop()