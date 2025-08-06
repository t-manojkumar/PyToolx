import tkinter as tk
from tkinter import filedialog
from PIL import Image
from PIL.ExifTags import TAGS

def get_image_metadata(image_path):
    """Extracts EXIF metadata from an image file."""
    try:
        image = Image.open(image_path)
        exif_data = image._getexif()
        
        if not exif_data:
            return "No EXIF metadata found."

        metadata = {}
        for tag_id, value in exif_data.items():
            tag = TAGS.get(tag_id, tag_id)
            metadata[tag] = value
        
        # Format for display
        output = "--- Image Metadata ---\n"
        for tag, value in metadata.items():
            output += f"{tag}: {value}\n"
        return output

    except Exception as e:
        return f"An error occurred: {e}"

def main():
    """Main function to be executed."""
    # Create a hidden root window for the file dialog
    root = tk.Tk()
    root.withdraw()

    # Open file dialog to select an image
    print("Please select an image file...")
    filepath = filedialog.askopenfilename(
        title="Select an Image",
        filetypes=(("Image Files", "*.jpg *.jpeg *.png *.tiff"), ("All files", "*.*"))
    )

    if filepath:
        print(f"Analyzing file: {filepath}")
        metadata_result = get_image_metadata(filepath)
        print(metadata_result)
    else:
        print("No file selected.")

    # Keep the console window open for a bit so the user can see the output
    input("\nPress Enter to close this window...")


if __name__ == "__main__":
    # Ensure Pillow is installed
    try:
        from PIL import Image, ExifTags
    except ImportError:
        print("Pillow library not found. Please install it by running:")
        print("pip install Pillow")
        input("Press Enter to exit.")
        exit()

    main()