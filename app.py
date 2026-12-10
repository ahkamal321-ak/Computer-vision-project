
import customtkinter as ctk
from PIL import Image
from main import VirtualMouseEngine


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class VirtualMouseApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AI Virtual Mouse")
        self.geometry("1100x750")
        self.minsize(900, 650)
        self.configure(fg_color="#0B1020")

        self.engine = VirtualMouseEngine()
        self.camera_image = None

        self.create_sidebar()
        self.create_main_area()

        self.protocol("WM_DELETE_WINDOW", self.close_app)

        self.update_preview()

    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#11182B"
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="◈  AI VIRTUAL",
            font=("Arial", 23, "bold"),
            text_color="#8B7CFF"
        ).pack(pady=(35, 0))

        ctk.CTkLabel(
            sidebar,
            text="       MOUSE",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=(0, 40))

        ctk.CTkLabel(
            sidebar,
            text="WORKSPACE",
            font=("Arial", 11, "bold"),
            text_color="#69748E"
        ).pack(anchor="w", padx=25, pady=(10, 15))

        self.nav_button(sidebar, "Dashboard", True)
        self.nav_button(sidebar, "Gesture Control")
        self.nav_button(sidebar, "Settings")

        ctk.CTkLabel(
            sidebar,
            text="AI Powered • Computer Vision",
            font=("Arial", 10),
            text_color="#69748E"
        ).pack(side="bottom", pady=25)

    def nav_button(self, parent, text, active=False):

        ctk.CTkButton(
            parent,
            text=f"   {text}",
            height=45,
            corner_radius=10,
            anchor="w",
            fg_color="#252B49" if active else "transparent",
            hover_color="#252B49",
            text_color="white",
            font=("Arial", 14),
            command=lambda: print(f"Selected: {text}")
        ).pack(fill="x", padx=15, pady=5)

    def create_main_area(self):

        self.main = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.main.pack(
            side="right",
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        header.pack(fill="x", pady=(0, 25))

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=("Arial", 30, "bold"),
            text_color="white"
        ).pack(side="left")

        self.status_label = ctk.CTkLabel(
            header,
            text="● SYSTEM OFFLINE",
            text_color="#FF6B78",
            font=("Arial", 12, "bold")
        )
        self.status_label.pack(side="right", padx=10)

        self.create_stats()
        self.create_camera_section()
        self.create_controls()

    def create_stats(self):

        stats = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        stats.pack(fill="x", pady=(0, 20))

        self.hand_value = self.create_stat_card(
            stats, "HAND TRACKING", "Inactive"
        )

        self.left_value = self.create_stat_card(
            stats, "LEFT CLICKS", "0"
        )

        self.right_value = self.create_stat_card(
            stats, "RIGHT CLICKS", "0"
        )

    def create_stat_card(self, parent, title, value):

        card = ctk.CTkFrame(
            parent,
            fg_color="#151D33",
            corner_radius=15,
            height=95
        )
        card.pack(
            side="left",
            fill="x",
            expand=True,
            padx=6
        )
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 11, "bold"),
            text_color="#8995B0"
        ).pack(anchor="w", padx=15, pady=(15, 5))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 21, "bold"),
            text_color="white"
        )
        value_label.pack(anchor="w", padx=15)

        return value_label

    def create_camera_section(self):

        camera_card = ctk.CTkFrame(
            self.main,
            fg_color="#151D33",
            corner_radius=18
        )
        camera_card.pack(
            fill="both",
            expand=True,
            pady=(0, 20)
        )

        ctk.CTkLabel(
            camera_card,
            text="LIVE CAMERA FEED",
            font=("Arial", 14, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=20, pady=(18, 10))

        self.camera_preview = ctk.CTkFrame(
            camera_card,
            fg_color="#090E1A",
            corner_radius=12
        )
        self.camera_preview.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        self.camera_label = ctk.CTkLabel(
            self.camera_preview,
            text="CAMERA PREVIEW\n\nPress START to activate your virtual mouse",
            font=("Arial", 17),
            text_color="#77839F"
        )
        self.camera_label.pack(
            fill="both",
            expand=True
        )

    def create_controls(self):

        controls = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        controls.pack(fill="x")

        self.start_button = ctk.CTkButton(
            controls,
            text="▶  START",
            height=45,
            width=160,
            corner_radius=10,
            fg_color="#6555E8",
            hover_color="#5142C5",
            font=("Arial", 14, "bold"),
            command=self.start_system
        )
        self.start_button.pack(side="left", padx=(0, 10))

        self.stop_button = ctk.CTkButton(
            controls,
            text="■  STOP",
            height=45,
            width=130,
            corner_radius=10,
            fg_color="#292F43",
            hover_color="#3A435D",
            font=("Arial", 14, "bold"),
            command=self.stop_system
        )
        self.stop_button.pack(side="left")

    def start_system(self):

        self.engine.start()

        self.status_label.configure(
            text="● STARTING CAMERA",
            text_color="#FACC15"
        )

    def stop_system(self):

        self.engine.stop()

        self.status_label.configure(
            text="● STOPPING",
            text_color="#FACC15"
        )

    def update_preview(self):

        frame = self.engine.get_frame()

        if frame is not None:

            image = Image.fromarray(frame)

            preview_width = max(
                300,
                self.camera_preview.winfo_width() - 40
            )

            preview_height = max(
                200,
                self.camera_preview.winfo_height() - 50
            )

            image.thumbnail(
                (preview_width, preview_height)
            )

            self.camera_image = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=image.size
            )

            self.camera_label.configure(
                image=self.camera_image,
                text=""
            )

        elif self.engine.status == "SYSTEM OFFLINE":

            self.camera_label.configure(
                image=None,
                text="CAMERA PREVIEW\n\nPress START to activate your virtual mouse"
            )

        elif self.engine.status == "CAMERA NOT AVAILABLE":

            self.camera_label.configure(
                image=None,
                text="CAMERA NOT AVAILABLE\n\nCheck your webcam connection"
            )

        self.status_label.configure(
            text=f"● {self.engine.status}",
            text_color=(
                "#4ADE80"
                if self.engine.status not in [
                    "SYSTEM OFFLINE",
                    "CAMERA NOT AVAILABLE"
                ] and not self.engine.status.startswith("ERROR")
                else "#FF6B78"
            )
        )

        self.hand_value.configure(
            text=(
                "Detected"
                if self.engine.status not in [
                    "SYSTEM OFFLINE",
                    "STARTING CAMERA",
                    "CAMERA NOT AVAILABLE",
                    "HAND NOT DETECTED"
                ] and not self.engine.status.startswith("ERROR")
                else "Not Detected"
            )
        )

        self.left_value.configure(
            text=str(self.engine.left_clicks)
        )

        self.right_value.configure(
            text=str(self.engine.right_clicks)
        )

        self.after(60, self.update_preview)

    def close_app(self):

        self.engine.stop()
        self.destroy()


if __name__ == "__main__":

    app = VirtualMouseApp()
    app.mainloop()
