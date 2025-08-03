import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import zipfile
import os
import shutil
from pathlib import Path
import threading
import queue
from typing import List, Tuple
import time
import datetime

class ZipExtractorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Batch ZIP Extractor")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Variables
        self.selected_files = []
        self.destination_path = tk.StringVar()
        self.is_extracting = False
        self.cancel_extraction = False
        self.auto_rename_long_paths = False
        
        # File conflict resolution settings
        self.conflict_resolution = None  # 'overwrite', 'skip', 'rename'
        self.apply_to_all_conflicts = False
        
        # Queues for thread communication
        self.progress_queue = queue.Queue()
        self.log_queue = queue.Queue()
        self.dialog_queue = queue.Queue()
        self.response_queue = queue.Queue()
        
        self.setup_ui()
        self.check_queues()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        # File selection section
        ttk.Label(main_frame, text="Select ZIP Files:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        ttk.Button(main_frame, text="Select ZIP Files", command=self.select_files).grid(row=1, column=0, sticky=tk.W, padx=(0, 10))
        
        self.files_label = ttk.Label(main_frame, text="No files selected", foreground="gray")
        self.files_label.grid(row=1, column=1, sticky=(tk.W, tk.E))
        
        # Files listbox
        files_frame = ttk.Frame(main_frame)
        files_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        files_frame.columnconfigure(0, weight=1)
        files_frame.rowconfigure(0, weight=1)
        
        self.files_listbox = tk.Listbox(files_frame, height=8)
        self.files_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        files_scrollbar = ttk.Scrollbar(files_frame, orient="vertical", command=self.files_listbox.yview)
        files_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.files_listbox.configure(yscrollcommand=files_scrollbar.set)
        
        # Destination selection section
        ttk.Label(main_frame, text="Destination Folder:", font=('Arial', 12, 'bold')).grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(20, 5))
        
        dest_frame = ttk.Frame(main_frame)
        dest_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        dest_frame.columnconfigure(1, weight=1)
        
        ttk.Button(dest_frame, text="Set Destination", command=self.select_destination).grid(row=0, column=0, padx=(0, 10))
        
        self.dest_entry = ttk.Entry(dest_frame, textvariable=self.destination_path, state="readonly")
        self.dest_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Progress section
        progress_frame = ttk.Frame(main_frame)
        progress_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.status_label = ttk.Label(progress_frame, text="Ready to extract")
        self.status_label.grid(row=1, column=0, sticky=tk.W)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=(20, 0))
        
        self.extract_button = ttk.Button(button_frame, text="Extract All", command=self.start_extraction, style="Accent.TButton")
        self.extract_button.grid(row=0, column=0, padx=(0, 10))
        
        self.cancel_button = ttk.Button(button_frame, text="Cancel", command=self.cancel_operation, state="disabled")
        self.cancel_button.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(button_frame, text="Clear All", command=self.clear_all).grid(row=0, column=2, padx=(0, 10))
        
        self.show_logs_var = tk.BooleanVar()
        ttk.Checkbutton(button_frame, text="Show Logs", variable=self.show_logs_var, command=self.toggle_logs).grid(row=0, column=3)
        
        # Log section (initially hidden)
        self.log_frame = ttk.LabelFrame(main_frame, text="Extraction Logs", padding="10")
        self.log_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        self.log_frame.columnconfigure(0, weight=1)
        self.log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(self.log_frame, height=10, state=tk.DISABLED, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        log_button_frame = ttk.Frame(self.log_frame)
        log_button_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(log_button_frame, text="Clear Logs", command=self.clear_logs).pack(side=tk.LEFT)
        ttk.Button(log_button_frame, text="Save Logs", command=self.save_logs).pack(side=tk.LEFT, padx=(10, 0))
        
        # Hide logs initially
        self.log_frame.grid_remove()
        
    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Select ZIP files",
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        
        if files:
            self.selected_files = list(files)
            self.update_files_display()
            
    def update_files_display(self):
        self.files_listbox.delete(0, tk.END)
        
        if self.selected_files:
            self.files_label.config(text=f"{len(self.selected_files)} file(s) selected", foreground="black")
            for file_path in self.selected_files:
                filename = os.path.basename(file_path)
                self.files_listbox.insert(tk.END, filename)
        else:
            self.files_label.config(text="No files selected", foreground="gray")
            
    def select_destination(self):
        folder = filedialog.askdirectory(title="Select destination folder")
        if folder:
            self.destination_path.set(folder)
            
    def clear_all(self):
        if self.is_extracting:
            messagebox.showwarning("Warning", "Cannot clear while extraction is in progress.")
            return
            
        self.selected_files = []
        self.destination_path.set("")
        self.update_files_display()
        self.progress_var.set(0)
        self.status_label.config(text="Ready to extract")
        self.clear_logs()
        
    def start_extraction(self):
        if not self.selected_files:
            messagebox.showerror("Error", "Please select at least one ZIP file.")
            return
            
        if not self.destination_path.get():
            messagebox.showerror("Error", "Please select a destination folder.")
            return
            
        self.is_extracting = True
        self.cancel_extraction = False
        self.auto_rename_long_paths = False
        self.conflict_resolution = None
        self.apply_to_all_conflicts = False
        
        # Update UI state
        self.extract_button.config(state="disabled")
        self.cancel_button.config(state="normal")
        self.progress_var.set(0)
        self.status_label.config(text="Starting extraction...")
        self.log_message("INFO", "=== Iniciando extração em lote ===")
        self.log_message("INFO", f"Arquivos selecionados: {len(self.selected_files)}")
        self.log_message("INFO", f"Destino: {self.destination_path.get()}")
        
        # Start extraction in separate thread
        extraction_thread = threading.Thread(target=self.extract_files_thread, daemon=True)
        extraction_thread.start()
        
    def cancel_operation(self):
        self.cancel_extraction = True
        self.status_label.config(text="Cancelling...")
        
    def extract_files_thread(self):
        try:
            total_files = len(self.selected_files)
            self.log_queue.put(("INFO", f"Processando {total_files} arquivo(s) ZIP"))
            
            for i, zip_path in enumerate(self.selected_files):
                if self.cancel_extraction:
                    self.log_queue.put(("WARNING", "Extração cancelada pelo usuário"))
                    break
                    
                zip_name = os.path.basename(zip_path)
                self.progress_queue.put(("status", f"Extraindo {zip_name}... ({i+1}/{total_files})"))
                self.log_queue.put(("INFO", f"[{i+1}/{total_files}] Iniciando extração: {zip_name}"))
                
                try:
                    files_extracted = self.extract_single_zip(zip_path)
                    self.log_queue.put(("SUCCESS", f"✓ {zip_name} extraído com sucesso ({files_extracted} arquivos)"))
                except Exception as e:
                    error_msg = f"Erro ao extrair {zip_name}: {str(e)}"
                    self.progress_queue.put(("error", error_msg))
                    self.log_queue.put(("ERROR", f"✗ {error_msg}"))
                    continue
                    
                # Update progress
                progress = ((i + 1) / total_files) * 100
                self.progress_queue.put(("progress", progress))
                
            if self.cancel_extraction:
                self.progress_queue.put(("status", "Extração cancelada"))
                self.log_queue.put(("WARNING", "=== Extração cancelada ==="))
            else:
                self.progress_queue.put(("status", "Extração concluída com sucesso!"))
                self.progress_queue.put(("complete", None))
                self.log_queue.put(("SUCCESS", "=== Extração concluída com sucesso! ==="))
                
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            self.progress_queue.put(("error", error_msg))
            self.log_queue.put(("ERROR", f"ERRO CRÍTICO: {error_msg}"))
        finally:
            self.progress_queue.put(("finished", None))
            
    def extract_single_zip(self, zip_path: str) -> int:
        zip_name = Path(zip_path).stem
        dest_folder = Path(self.destination_path.get())
        
        self.log_queue.put(("INFO", f"  Extraindo diretamente para: {dest_folder}"))
        
        # Ensure destination folder exists
        try:
            dest_folder.mkdir(parents=True, exist_ok=True)
            self.log_queue.put(("INFO", f"  ✓ Pasta de destino confirmada: {dest_folder}"))
        except Exception as e:
            self.log_queue.put(("ERROR", f"  ✗ Erro ao acessar pasta de destino: {str(e)}"))
            raise
        
        files_extracted = 0
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                total_files_in_zip = len(file_list)
                self.log_queue.put(("INFO", f"  Arquivo contém {total_files_in_zip} itens"))
                
                for idx, member in enumerate(file_list):
                    if self.cancel_extraction:
                        self.log_queue.put(("WARNING", f"  Extração cancelada no arquivo {idx+1}/{total_files_in_zip}"))
                        break
                    
                    # Skip directories
                    if member.endswith('/'):
                        continue
                    
                    # Log progress every 10 files or for important files
                    if idx % 10 == 0 or idx == total_files_in_zip - 1:
                        self.log_queue.put(("INFO", f"  Progresso: {idx+1}/{total_files_in_zip} - {member[:50]}{'...' if len(member) > 50 else ''}"))
                    
                    original_member = member
                    final_member = member
                    
                    # Handle long paths
                    full_path = dest_folder / member
                    if len(str(full_path)) > 260:  # Windows MAX_PATH limit
                        self.log_queue.put(("WARNING", f"  Caminho muito longo detectado: {member}"))
                        
                        if not self.auto_rename_long_paths:
                            self.log_queue.put(("INFO", f"  Solicitando renomeação para: {member}"))
                            # Ask user for rename
                            self.dialog_queue.put(("long_path", member, str(full_path)))
                            
                            # Wait for user response
                            while True:
                                if self.cancel_extraction:
                                    return files_extracted
                                try:
                                    response = self.response_queue.get_nowait()
                                    if response[0] == "rename_response":
                                        new_name, apply_to_all = response[1], response[2]
                                        if apply_to_all:
                                            self.auto_rename_long_paths = True
                                            self.log_queue.put(("INFO", f"  Modo auto-renomeação ativado"))
                                        final_member = new_name
                                        self.log_queue.put(("INFO", f"  Arquivo renomeado para: {new_name}"))
                                        break
                                except queue.Empty:
                                    time.sleep(0.1)
                                    continue
                        else:
                            # Auto rename
                            old_member = final_member
                            final_member = self.auto_rename_long_path(final_member)
                            self.log_queue.put(("INFO", f"  Auto-renomeado: {old_member} -> {final_member}"))
                    
                    # Check for file conflicts
                    final_path = dest_folder / final_member
                    if final_path.exists():
                        self.log_queue.put(("WARNING", f"  Conflito detectado: {final_member} já existe"))
                        
                        if not self.apply_to_all_conflicts:
                            # Ask user how to resolve conflict
                            self.dialog_queue.put(("file_conflict", final_member, str(final_path)))
                            
                            # Wait for user response
                            while True:
                                if self.cancel_extraction:
                                    return files_extracted
                                try:
                                    response = self.response_queue.get_nowait()
                                    if response[0] == "conflict_response":
                                        action, apply_to_all = response[1], response[2]
                                        if apply_to_all:
                                            self.apply_to_all_conflicts = True
                                            self.conflict_resolution = action
                                            self.log_queue.put(("INFO", f"  Aplicando '{action}' para todos os conflitos futuros"))
                                        
                                        if action == "skip":
                                            self.log_queue.put(("INFO", f"  Pulando arquivo: {final_member}"))
                                            break
                                        elif action == "rename":
                                            final_member = self.get_unique_filename(dest_folder, final_member)
                                            final_path = dest_folder / final_member
                                            self.log_queue.put(("INFO", f"  Renomeando para: {final_member}"))
                                        # For overwrite, we just continue with extraction
                                        break
                                except queue.Empty:
                                    time.sleep(0.1)
                                    continue
                        else:
                            # Apply the saved resolution
                            if self.conflict_resolution == "skip":
                                self.log_queue.put(("INFO", f"  Pulando arquivo (aplicando regra): {final_member}"))
                                continue
                            elif self.conflict_resolution == "rename":
                                final_member = self.get_unique_filename(dest_folder, final_member)
                                final_path = dest_folder / final_member
                                self.log_queue.put(("INFO", f"  Renomeando (aplicando regra): {final_member}"))
                            # For overwrite, we just continue with extraction
                            
                    try:
                        # Extract to temporary location first
                        temp_path = dest_folder / f"temp_{original_member}"
                        temp_path.parent.mkdir(parents=True, exist_ok=True)
                        
                        zip_ref.extract(original_member, dest_folder)
                        
                        # Move to final location if different
                        if final_member != original_member:
                            extracted_path = dest_folder / original_member
                            final_path.parent.mkdir(parents=True, exist_ok=True)
                            extracted_path.rename(final_path)
                            
                        files_extracted += 1
                        
                    except Exception as e:
                        warning_msg = f"Arquivo ignorado {final_member}: {str(e)}"
                        self.progress_queue.put(("warning", warning_msg))
                        self.log_queue.put(("WARNING", f"  ⚠ {warning_msg}"))
                        
        except zipfile.BadZipFile:
            error_msg = f"Arquivo ZIP corrompido ou inválido: {zip_path}"
            self.log_queue.put(("ERROR", f"  ✗ {error_msg}"))
            raise Exception(error_msg)
        except Exception as e:
            self.log_queue.put(("ERROR", f"  ✗ Erro durante extração: {str(e)}"))
            raise
            
        return files_extracted
                    
    def auto_rename_long_path(self, original_path: str) -> str:
        """Automatically shorten long file paths"""
        path_obj = Path(original_path)
        name = path_obj.stem[:50]  # Limit to 50 characters
        suffix = path_obj.suffix
        return f"{name}{suffix}"
        
    def get_unique_filename(self, dest_folder: Path, filename: str) -> str:
        """Generate a unique filename by adding a number suffix"""
        path_obj = Path(filename)
        name = path_obj.stem
        suffix = path_obj.suffix
        
        counter = 1
        while True:
            new_filename = f"{name} ({counter}){suffix}"
            if not (dest_folder / new_filename).exists():
                return new_filename
            counter += 1
        
    def show_long_path_dialog(self, original_name: str, full_path: str):
        """Show dialog for renaming long paths"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Path Too Long")
        dialog.geometry("500x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="File path is too long:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        
        # Show problematic path
        path_text = tk.Text(frame, height=3, wrap=tk.WORD)
        path_text.pack(fill=tk.X, pady=(5, 10))
        path_text.insert(tk.END, full_path)
        path_text.config(state=tk.DISABLED)
        
        ttk.Label(frame, text="Enter a shorter name:").pack(anchor=tk.W)
        
        name_var = tk.StringVar(value=self.auto_rename_long_path(original_name))
        name_entry = ttk.Entry(frame, textvariable=name_var, width=50)
        name_entry.pack(fill=tk.X, pady=(5, 10))
        name_entry.select_range(0, tk.END)
        name_entry.focus()
        
        apply_all_var = tk.BooleanVar()
        ttk.Checkbutton(frame, text="Apply to all subsequent long paths", variable=apply_all_var).pack(anchor=tk.W, pady=(0, 10))
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X)
        
        def on_ok():
            self.response_queue.put(("rename_response", name_var.get(), apply_all_var.get()))
            dialog.destroy()
            
        def on_cancel():
            self.cancel_extraction = True
            dialog.destroy()
            
        ttk.Button(button_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel Extraction", command=on_cancel).pack(side=tk.LEFT)
        
        # Bind Enter key to OK
        dialog.bind('<Return>', lambda e: on_ok())
        
    def show_file_conflict_dialog(self, filename: str, full_path: str):
        """Show dialog for resolving file conflicts"""
        dialog = tk.Toplevel(self.root)
        dialog.title("File Conflict")
        dialog.geometry("500x350")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="File already exists:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        
        # Show conflicting file path
        path_text = tk.Text(frame, height=2, wrap=tk.WORD)
        path_text.pack(fill=tk.X, pady=(5, 15))
        path_text.insert(tk.END, full_path)
        path_text.config(state=tk.DISABLED)
        
        ttk.Label(frame, text="How would you like to resolve this conflict?", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        # Radio buttons for conflict resolution
        resolution_var = tk.StringVar(value="overwrite")
        
        ttk.Radiobutton(frame, text="Overwrite - Replace the existing file with the new one", 
                       variable=resolution_var, value="overwrite").pack(anchor=tk.W, pady=2)
        
        ttk.Radiobutton(frame, text="Skip - Keep the existing file and don't extract the new one", 
                       variable=resolution_var, value="skip").pack(anchor=tk.W, pady=2)
        
        ttk.Radiobutton(frame, text="Rename - Keep both files by renaming the new one", 
                       variable=resolution_var, value="rename").pack(anchor=tk.W, pady=2)
        
        # Apply to all checkbox
        apply_all_var = tk.BooleanVar()
        ttk.Checkbutton(frame, text="Apply this decision to all future conflicts", 
                       variable=apply_all_var).pack(anchor=tk.W, pady=(15, 10))
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        def on_ok():
            self.response_queue.put(("conflict_response", resolution_var.get(), apply_all_var.get()))
            dialog.destroy()
            
        def on_cancel():
            self.cancel_extraction = True
            dialog.destroy()
            
        ttk.Button(button_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel Extraction", command=on_cancel).pack(side=tk.LEFT)
        
        # Bind Enter key to OK
        dialog.bind('<Return>', lambda e: on_ok())
        
    def check_queues(self):
        """Check for messages from worker thread"""
        # Check progress queue
        try:
            while True:
                msg_type, data = self.progress_queue.get_nowait()
                
                if msg_type == "progress":
                    self.progress_var.set(data)
                elif msg_type == "status":
                    self.status_label.config(text=data)
                elif msg_type == "error":
                    messagebox.showerror("Error", data)
                elif msg_type == "warning":
                    print(f"Warning: {data}")  # Could show in a log window
                elif msg_type == "complete":
                    messagebox.showinfo("Success", "All files extracted successfully!")
                elif msg_type == "finished":
                    self.is_extracting = False
                    self.extract_button.config(state="normal")
                    self.cancel_button.config(state="disabled")
                    
        except queue.Empty:
            pass
            
        # Check dialog queue
        try:
            while True:
                msg_type, *args = self.dialog_queue.get_nowait()
                
                if msg_type == "long_path":
                    original_name, full_path = args
                    self.show_long_path_dialog(original_name, full_path)
                elif msg_type == "file_conflict":
                    filename, full_path = args
                    self.show_file_conflict_dialog(filename, full_path)
                    
        except queue.Empty:
            pass
            
        # Check log queue
        try:
            while True:
                log_level, message = self.log_queue.get_nowait()
                self.add_log_message(log_level, message)
                    
        except queue.Empty:
            pass
            
        # Schedule next check
        self.root.after(100, self.check_queues)
        
    def toggle_logs(self):
        """Show/hide the log section"""
        if self.show_logs_var.get():
            self.log_frame.grid()
            self.root.geometry("800x800")  # Expand window
        else:
            self.log_frame.grid_remove()
            self.root.geometry("800x600")  # Shrink window
            
    def log_message(self, level: str, message: str):
        """Add a message to the log queue"""
        self.log_queue.put((level, message))
        
    def add_log_message(self, level: str, message: str):
        """Add a message to the log display"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        # Color coding for different log levels
        colors = {
            "INFO": "black",
            "SUCCESS": "green",
            "WARNING": "orange",
            "ERROR": "red"
        }
        
        color = colors.get(level, "black")
        
        self.log_text.config(state=tk.NORMAL)
        
        # Insert timestamp
        self.log_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        
        # Insert level with color
        self.log_text.insert(tk.END, f"[{level}] ", level.lower())
        
        # Insert message
        self.log_text.insert(tk.END, f"{message}\n")
        
        # Configure tags for colors
        self.log_text.tag_config("timestamp", foreground="gray")
        self.log_text.tag_config("info", foreground="black")
        self.log_text.tag_config("success", foreground="green")
        self.log_text.tag_config("warning", foreground="orange")
        self.log_text.tag_config("error", foreground="red")
        
        # Auto-scroll to bottom
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
    def clear_logs(self):
        """Clear all log messages"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        
    def save_logs(self):
        """Save logs to a file"""
        if not self.log_text.get(1.0, tk.END).strip():
            messagebox.showinfo("Info", "Não há logs para salvar.")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Salvar logs",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Batch ZIP Extractor - Log Export\n")
                    f.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(self.log_text.get(1.0, tk.END))
                messagebox.showinfo("Sucesso", f"Logs salvos em: {filename}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar logs: {str(e)}")
        
def main():
    root = tk.Tk()
    app = ZipExtractorGUI(root)
    root.mainloop()
    
if __name__ == "__main__":
    main()