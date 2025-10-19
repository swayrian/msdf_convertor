import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import os
import subprocess
import threading
from fontTools.ttLib import TTFont # Assuming fontTools is installed for character extraction

__version__ = "1.0.0" # <--- Add this line for the version number

class MSDFFontConverter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MSDF Font Converter")
        # Increased window size to fit all elements
        self.geometry("600x650")
        self.minsize(600, 650)  # Set minimum window size
        
        # --- Add this line to set the ttk theme ---
        style = ttk.Style(self)
        style.theme_use('clam') 
        # -----------------------------------------
        
        self.selected_font = None
        self.output_folder = os.path.join(os.path.expanduser("~"), "Documents", "FontOutput")
        
        # Create output folder if it doesn't exist
        os.makedirs(self.output_folder, exist_ok=True)
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Font selection
        font_frame = ttk.LabelFrame(main_frame, text="Font Selection")
        font_frame.pack(fill="x", pady=(0, 10))
        
        self.font_label = ttk.Label(font_frame, text="No font selected")
        self.font_label.pack(side="left", padx=10, pady=10)
        
        select_btn = ttk.Button(font_frame, text="Select Font File (.ttf, .otf, .woff)", command=self.select_font)
        select_btn.pack(side="right", padx=10, pady=10)
        
        # Parameters frame
        params_frame = ttk.LabelFrame(main_frame, text="Conversion Parameters")
        params_frame.pack(fill="x", pady=(0, 10))
        
        # Font size
        ttk.Label(params_frame, text="Font Size:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.font_size = ttk.Spinbox(params_frame, from_=12, to=200, increment=1, width=10)
        self.font_size.set(82)
        self.font_size.grid(row=0, column=1, padx=10, pady=5, sticky="w")
        
        # Texture size
        ttk.Label(params_frame, text="Texture Size:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.texture_size = ttk.Combobox(params_frame, values=["512", "1024", "2048", "4096"], width=10)
        self.texture_size.set("1024")
        self.texture_size.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        
        # Distance range
        ttk.Label(params_frame, text="Distance Range:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.distance_range = ttk.Spinbox(params_frame, from_=1, to=10, increment=1, width=10)
        self.distance_range.set(4)
        self.distance_range.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        
        # Texture padding
        ttk.Label(params_frame, text="Texture Padding:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.texture_padding = ttk.Spinbox(params_frame, from_=1, to=20, increment=1, width=10)
        self.texture_padding.set(4)
        self.texture_padding.grid(row=3, column=1, padx=10, pady=5, sticky="w")
        
        # Output type
        ttk.Label(params_frame, text="Output Type:").grid(row=4, column=0, padx=10, pady=5, sticky="w")
        self.output_type = ttk.Combobox(params_frame, values=["json", "xml(fnt)"], width=10)
        self.output_type.set("xml(fnt)")  # Default to FNT format
        self.output_type.grid(row=4, column=1, padx=10, pady=5, sticky="w")
        
        # Output folder
        output_folder_frame = ttk.Frame(main_frame)
        output_folder_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(output_folder_frame, text="Output folder:").pack(side="left", padx=10)
        self.folder_label = ttk.Label(output_folder_frame, text=self.output_folder)
        self.folder_label.pack(side="left", padx=10)
        
        folder_btn = ttk.Button(output_folder_frame, text="Browse...", command=self.select_output_folder)
        folder_btn.pack(side="right", padx=10)
        
        # Charset
        charset_frame = ttk.LabelFrame(main_frame, text="Character Set")
        charset_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        charset_header = ttk.Frame(charset_frame)
        charset_header.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(charset_header, text="Preset:").pack(side="left")
        self.charset_combo = ttk.Combobox(charset_header, values=["ASCII", "EASCII", "Full Character Set", "Custom"], width=15)
        self.charset_combo.set("ASCII")
        self.charset_combo.pack(side="left", padx=10)
        self.charset_combo.bind("<<ComboboxSelected>>", self.update_charset)
        
        extract_btn = ttk.Button(charset_header, text="Extract All Characters", command=self.extract_all_chars)
        extract_btn.pack(side="right", padx=10)
        
        self.charset_text = tk.Text(charset_frame, height=5, wrap="word")
        self.charset_text.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Set default charset text
        self.charset_text.insert("1.0", " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~")
        
        # Create a separate frame for status and convert button
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill="x", pady=(0, 5))
        
        # Progress bar frame
        progress_frame = ttk.Frame(bottom_frame)
        progress_frame.pack(fill="x", pady=5)
        
        # Progress bar - made it hidden by default
        self.progress = ttk.Progressbar(progress_frame, mode="indeterminate")
        self.progress.pack(fill="x")
        self.progress.pack_forget()  # Hide it initially
        
        # Status label
        self.status_label = ttk.Label(bottom_frame, text="Ready")
        self.status_label.pack(pady=5)
        
        # Convert button - moved to its own frame to ensure visibility
        convert_btn_frame = ttk.Frame(main_frame)
        convert_btn_frame.pack(fill="x", pady=5)
        
        convert_btn = ttk.Button(convert_btn_frame, text="Convert", command=self.convert_font)
        convert_btn.pack(pady=5, ipadx=20, ipady=5)  # Made button bigger
    
    def select_font(self):
        filetypes = [
            ("Font files", "*.ttf *.otf *.woff"),
            ("TrueType Font", "*.ttf"),
            ("OpenType Font", "*.otf"),
            ("Web Open Font Format", "*.woff"),
            ("All files", "*.*")
        ]
        
        font_path = filedialog.askopenfilename(title="Select Font File", filetypes=filetypes)
        
        if font_path:
            self.selected_font = font_path
            self.font_label.config(text=os.path.basename(font_path))
    
    def select_output_folder(self):
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder = folder
            self.folder_label.config(text=folder)
            # Create the output folder if it doesn't exist
            os.makedirs(self.output_folder, exist_ok=True)
    
    def update_charset(self, event):
        charset_type = self.charset_combo.get()
        
        if charset_type == "ASCII":
            charset = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"
        elif charset_type == "EASCII":
            charset = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~€‚ƒ„…†‡ˆ‰Š‹ŒŽ''\"\"•–—˜™š›œžŸ ¡¢£¤¥¦§¨©ª«¬­®¯°±²³´µ¶·¸¹º»¼½¾¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿ"
        elif charset_type == "Full Character Set":
            charset = """!"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_`abcdefghijklmnopqrstuvwxyz{|}~ ¡¢£¤¥¦§¨©ª«¬­®¯°±²³´µ¶·¸¹º»¼½¾¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿĀāĂăĄąĆćĈĉĊċČčĎďĐđĒēĔĕĖėĘęĚěĜĝĞğĠġĢģĤĥĦħĨĩĪīĬĭĮįİıĲĳĴĵĶķĸĹĺĻļĽľĿŀŁłŃńŅņŇňŉŊŋŌōŎŏŐőŒœŔŕŖŗŘřŚśŜŝŞşŠšŢţŤťŦŧŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽžƏƒƠơƯưǍǎǏǐǑǒǓǔǕūǗǘǙǚǛǜǦǧǺǻǼǽǾǿȘșȚțȷɑəʻʼʾʿˆˇˈˉˊˋˌ˘˙˚˛˜˝̧̨̛̣̤̦̮̱̀́̂̃̄̆̇̈̉̊̋̌ΔΩδμπωṠṢṄ"""
        else:
            # Don't change if it's custom
            return
        
        # Clear and insert new charset
        self.charset_text.delete("1.0", tk.END)
        self.charset_text.insert("1.0", charset)
    
    def extract_all_chars(self):
        if not self.selected_font:
            self.status_label.config(text="Error: No font selected!")
            return
            
        self.status_label.config(text="Extracting characters, please wait...")
        
        # Show and start progress bar
        self.progress.pack(fill="x")
        self.progress.start()
        self.update_idletasks()  # Force UI update
        
        def extract_thread():
            try:
                all_chars = get_all_characters_from_font(self.selected_font)
                
                # Update UI safely from the main thread
                self.after(0, lambda: self._finish_extraction(all_chars))
                
            except Exception as e:
                self.after(0, lambda: self._handle_extraction_error(str(e)))
        
        thread = threading.Thread(target=extract_thread)
        thread.daemon = True
        thread.start()
    
    def _finish_extraction(self, all_chars):
        # Stop and hide progress bar
        self.progress.stop()
        self.progress.pack_forget()
        
        # Update status and text area
        self.status_label.config(text=f"Characters extracted ({len(all_chars)} glyphs)")
        self.charset_text.delete("1.0", tk.END)
        self.charset_text.insert("1.0", all_chars)
    
    def _handle_extraction_error(self, error_msg):
        # Stop and hide progress bar
        self.progress.stop()
        self.progress.pack_forget()
        
        # Show error
        self.status_label.config(text=f"Error: {error_msg[:50]}...")
        messagebox.showerror("Extraction Error", f"Error extracting characters: {error_msg}")
    
    def convert_font(self):
        if not self.selected_font:
            self.status_label.config(text="Error: No font selected!")
            return
        
        # Check if we need to increase texture size for large character sets
        charset_length = len(self.charset_text.get("1.0", "end-1c"))
        current_texture_size = int(self.texture_size.get())
        
        # Suggest larger texture size for large character sets
        if charset_length > 500 and current_texture_size < 2048:
            if not messagebox.askyesno("Large Character Set", 
                                      f"You have {charset_length} characters which may not fit in a {current_texture_size}×{current_texture_size} texture.\n\nDo you want to increase the texture size to 2048×2048?"):
                # User chose not to increase texture size
                pass
            else:
                self.texture_size.set("2048")
        elif charset_length > 1000 and current_texture_size < 4096:
            if not messagebox.askyesno("Very Large Character Set", 
                                      f"You have {charset_length} characters which may not fit in a {current_texture_size}×{current_texture_size} texture.\n\nDo you want to increase the texture size to 4096×4096?"):
                # User chose not to increase texture size
                pass
            else:
                self.texture_size.set("4096")
        
        self.status_label.config(text="Converting... Please wait.")
        
        # Show and start progress bar
        self.progress.pack(fill="x")
        self.progress.start()
        self.update_idletasks()  # Force UI update
        
        # Create a thread to run the conversion process
        thread = threading.Thread(target=self._run_conversion)
        thread.daemon = True
        thread.start()
    
    def _run_conversion(self):
        try:
            # Get font base name for output files
            font_basename = os.path.splitext(os.path.basename(self.selected_font))[0]
            output_file = os.path.join(self.output_folder, font_basename)
            
            # Save charset to temp file
            charset_content = self.charset_text.get("1.0", "end-1c")
            charset_file = os.path.join(self.output_folder, "charset_temp.txt")
            with open(charset_file, "w", encoding="utf-8") as f:
                f.write(charset_content)
            
            # Choose output format
            output_format = "json"
            if "xml" in self.output_type.get():
                output_format = "xml"
            
            # Build command
            cmd = [
                "msdf-bmfont",
                "--reuse",
                "-i", charset_file,
                "-m", f"{self.texture_size.get()},{self.texture_size.get()}",
                "-s", self.font_size.get(),
                "-r", self.distance_range.get(),
                "-p", self.texture_padding.get(),
                "-t", "msdf",
                "-f", output_format,
                "-o", f"{output_file}.png",
                self.selected_font
            ]
            
            # Run command
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()
            
            # Update UI from the main thread
            if process.returncode == 0:
                self.after(0, lambda: self._conversion_success(output_file))
            else:
                error_msg = stderr.decode('utf-8')
                self.after(0, lambda: self._conversion_failed(error_msg))
                
        except Exception as e:
            self.after(0, lambda: self._conversion_error(str(e)))
    
    def _conversion_success(self, output_file):
        # Stop and hide progress bar
        self.progress.stop()
        self.progress.pack_forget()
        
        # Update status
        self.status_label.config(text=f"Success! Files saved to {self.output_folder}")
        
        # Try to open output folder
        try:
            if os.name == 'nt':  # Windows
                os.startfile(self.output_folder)
            elif os.name == 'posix':  # macOS or Linux
                subprocess.call(['open', self.output_folder])
        except:
            pass
    
    def _conversion_failed(self, error_msg):
        # Stop and hide progress bar
        self.progress.stop()
        self.progress.pack_forget()
        
        # Show error
        self.status_label.config(text="Error: Conversion failed")
        print(f"Error: {error_msg}")
        messagebox.showerror("Conversion Error", f"Error during conversion:\n\n{error_msg[:500]}")
    
    def _conversion_error(self, error_msg):
        # Stop and hide progress bar
        self.progress.stop()
        self.progress.pack_forget()
        
        # Show error
        self.status_label.config(text=f"Error: {error_msg[:50]}...")
        print(f"Exception: {error_msg}")
        messagebox.showerror("Error", f"An error occurred:\n\n{error_msg}")

def get_all_characters_from_font(font_path):
    # This function requires the 'fontTools' library.
    # If you don't have it, install it using: pip install fonttools
    
    try:
        # Open the font file
        font = TTFont(font_path)
        
        # Get the best character map
        cmap = font.getBestCmap()
        
        # Collect all characters
        all_chars = ""
        for unicode_value in cmap.keys():
            if 0 < unicode_value < 0x10000:  # Skip surrogates and non-BMP characters
                try:
                    all_chars += chr(unicode_value)
                except:
                    pass  # Skip characters that can't be represented
                    
        return all_chars
    except Exception as e:
        print(f"Error extracting characters: {str(e)}")
        raise

if __name__ == "__main__":
    app = MSDFFontConverter()
    app.mainloop()