import customtkinter as ctk
import pywinstyles  # For the glassy effect
from PIL import Image # For loading icons
import json
import subprocess
import os
from tkinter import filedialog, messagebox

# --- Basic Setup ---
APP_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(APP_DIR, 'scripts')
ASSETS_DIR = os.path.join(APP_DIR, 'assets')
MANIFEST_FILE = os.path.join(APP_DIR, 'manifest.json')

# Ensure directories and manifest exist
os.makedirs(SCRIPTS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True) # Make sure assets folder exists
if not os.path.exists(MANIFEST_FILE):
    with open(MANIFEST_FILE, 'w') as f:
        json.dump([], f)

class SnakeToolApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Snake Tool")
        self.geometry("800x600")
        
        # --- Apply Glassy Style ---
        pywinstyles.apply_style(self, "mica")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Load Icons ---
        # Make sure you have these .png files in your assets folder
        self.home_icon = ctk.CTkImage(light_image=Image.open(os.path.join(ASSETS_DIR, "home.png")), size=(20, 20))
        self.settings_icon = ctk.CTkImage(light_image=Image.open(os.path.join(ASSETS_DIR, "settings.png")), size=(20, 20))
        self.add_icon = ctk.CTkImage(light_image=Image.open(os.path.join(ASSETS_DIR, "add.png")), size=(48, 48))
        self.delete_icon = ctk.CTkImage(light_image=Image.open(os.path.join(ASSETS_DIR, "delete.png")), size=(16, 16))


        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=140, corner_radius=0, fg_color="transparent")
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsw")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Snake Tool", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Buttons now use icons and have no text
        self.home_button = ctk.CTkButton(self.sidebar_frame, image=self.home_icon, text="", command=self.home_button_event, width=40)
        self.home_button.grid(row=1, column=0, padx=20, pady=10)

        self.settings_button = ctk.CTkButton(self.sidebar_frame, image=self.settings_icon, text="", command=self.settings_button_event, width=40)
        self.settings_button.grid(row=5, column=0, padx=20, pady=10, sticky="s")


        # --- Main Frame for Tools ---
        self.tools_frame = ctk.CTkScrollableFrame(self, corner_radius=10, fg_color="transparent")
        self.tools_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.tools_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.load_and_display_tools()

    def load_and_display_tools(self):
        # Clear existing tool widgets
        for widget in self.tools_frame.winfo_children():
            widget.destroy()

        with open(MANIFEST_FILE, 'r') as f:
            tools = json.load(f)

        row, col = 0, 0
        for tool in tools:
            self.create_tool_button(tool, row, col)
            col += 1
            if col > 3:
                col = 0
                row += 1
        
        # Add the "Add Script" button at the end of the grid
        add_button = ctk.CTkButton(
            self.tools_frame, 
            text="", 
            image=self.add_icon,
            height=100,
            command=self.add_script_event
        )
        add_button.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

    def create_tool_button(self, tool_data, row, col):
        tool_name = tool_data.get('name', 'Unnamed Tool')
        
        # Create a container frame for each tool
        tool_container = ctk.CTkFrame(self.tools_frame)
        tool_container.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        tool_container.grid_rowconfigure(0, weight=1)
        tool_container.grid_columnconfigure(0, weight=1)

        # Main button to run the script
        main_button = ctk.CTkButton(
            tool_container,
            text=tool_name,
            height=100,
            command=lambda data=tool_data: self.run_tool(data.get('script_file'))
        )
        main_button.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Delete button in the top-right corner
        delete_button = ctk.CTkButton(
            tool_container,
            text="",
            image=self.delete_icon,
            width=20,
            height=20,
            fg_color="transparent",
            hover_color="#A00000",
            command=lambda data=tool_data: self.delete_tool(data)
        )
        delete_button.place(relx=1.0, rely=0.0, anchor="ne", x=-5, y=5)


    def delete_tool(self, tool_data):
        tool_name = tool_data.get('name')
        script_file = tool_data.get('script_file')

        # Ask for confirmation
        confirmed = messagebox.askyesno(
            title="Confirm Deletion",
            message=f"Are you sure you want to delete the tool '{tool_name}'?\nThis will permanently delete the script file."
        )

        if confirmed:
            # 1. Remove from manifest
            with open(MANIFEST_FILE, 'r') as f:
                tools = json.load(f)
            
            # Create a new list excluding the tool to be deleted
            updated_tools = [t for t in tools if t.get('script_file') != script_file]

            with open(MANIFEST_FILE, 'w') as f:
                json.dump(updated_tools, f, indent=2)

            # 2. Delete the script file
            script_path = os.path.join(SCRIPTS_DIR, script_file)
            if os.path.exists(script_path):
                os.remove(script_path)
                print(f"Deleted script: {script_path}")

            # 3. Refresh the UI
            self.load_and_display_tools()

    # --- Other methods (run_tool, add_script_event, etc.) remain the same ---
    # (Copy them from the previous version)

    def run_tool(self, script_file):
        if not script_file:
            print("Error: Script file not defined.")
            return
            
        script_path = os.path.join(SCRIPTS_DIR, script_file)
        if not os.path.exists(script_path):
            print(f"Error: Script not found at {script_path}")
            return
            
        print(f"Running tool: {script_file}")
        try:
            subprocess.Popen(['python', script_path], creationflags=subprocess.CREATE_NEW_CONSOLE)
        except Exception as e:
            print(f"Failed to run script: {e}")

    def add_script_event(self):
        filepath = filedialog.askopenfilename(
            title="Select a Python Script",
            filetypes=(("Python Files", "*.py"), ("All files", "*.*"))
        )
        if not filepath:
            return

        script_filename = os.path.basename(filepath)
        new_script_path = os.path.join(SCRIPTS_DIR, script_filename)
        
        import shutil
        shutil.copy(filepath, new_script_path)

        with open(MANIFEST_FILE, 'r+') as f:
            manifest_data = json.load(f)
            tool_name = os.path.splitext(script_filename)[0].replace('_', ' ').title()
            
            new_tool_entry = {
                "id": os.path.splitext(script_filename)[0],
                "name": tool_name,
                "description": "A newly added script.",
                "script_file": script_filename,
                "icon": None
            }
            manifest_data.append(new_tool_entry)
            
            f.seek(0)
            json.dump(manifest_data, f, indent=2)
        
        print(f"Added '{tool_name}' to tools.")
        self.load_and_display_tools()

    def home_button_event(self):
        print("Home button clicked")

    def settings_button_event(self):
        print("Settings button clicked")


if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    
    app = SnakeToolApp()
    app.mainloop()