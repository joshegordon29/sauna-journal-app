import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3
import datetime
import os
import openai
import random

class SaunaJournalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sauna Journal")
        self.root.geometry("800x600")
        
        # Load OpenAI API key from config file
        try:
            from config import OPENAI_API_KEY
            self.openai_api_key = OPENAI_API_KEY
        except ImportError:
            self.openai_api_key = None
            print("⚠️  No config.py found. Create config.py with your OPENAI_API_KEY to enable AI features.")
        
        self.use_openai = bool(self.openai_api_key and self.openai_api_key != "your-api-key-here")
        
        if self.use_openai:
            # Remove this line: openai.api_key = self.openai_api_key
            pass  # API key will be passed directly to OpenAI client
        
        # Initialize database
        self.init_database()
        
        # Check if first time user
        if self.is_first_time_user():
            self.show_welcome_screen()
        else:
            self.create_main_widgets()
    
    def init_database(self):
        """Initialize SQLite database"""
        self.conn = sqlite3.connect('sauna_journal.db')
        self.cursor = self.conn.cursor()
        
        # Create journal entries table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS journal_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                session_duration INTEGER,
                temperature INTEGER,
                thoughts TEXT,
                feelings TEXT,
                physical_sensations TEXT,
                overall_rating INTEGER,
                generated_prompt TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create user preferences table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_login_completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def is_first_time_user(self):
        """Check if this is the user's first time using the app"""
        self.cursor.execute('SELECT COUNT(*) FROM user_preferences WHERE first_login_completed = 1')
        count = self.cursor.fetchone()[0]
        return count == 0
    
    def show_welcome_screen(self):
        """Show welcome screen for first-time users"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        welcome_frame = ttk.Frame(self.root, padding="20")
        welcome_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Welcome message
        title_label = ttk.Label(welcome_frame, text="Welcome to Sauna Journal!", 
                               font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        intro_label = ttk.Label(welcome_frame, 
                               text="Let's personalize your journal experience.\nHow are you feeling today?",
                               font=("Arial", 12), justify=tk.CENTER)
        intro_label.grid(row=1, column=0, columnspan=2, pady=(0, 20))
        
        # Feeling input
        ttk.Label(welcome_frame, text="Current mood/feeling:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.feeling_text = scrolledtext.ScrolledText(welcome_frame, width=60, height=4)
        self.feeling_text.grid(row=3, column=0, columnspan=2, pady=5)
        self.feeling_text.insert("1.0", "I'm feeling...")
        
        # Buttons
        button_frame = ttk.Frame(welcome_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        self.generate_btn = ttk.Button(button_frame, text="Generate My Journal Prompt", 
                                      command=self.generate_welcome_prompt)
        self.generate_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Skip & Continue", 
                  command=self.complete_welcome).pack(side=tk.LEFT, padx=5)
        
        # Generated prompt area
        ttk.Label(welcome_frame, text="Your personalized prompt:", 
                 font=("Arial", 10, "bold")).grid(row=5, column=0, sticky=tk.W, pady=(20, 5))
        self.prompt_display = scrolledtext.ScrolledText(welcome_frame, width=60, height=6)
        self.prompt_display.grid(row=6, column=0, columnspan=2, pady=5)
        self.prompt_display.config(state=tk.DISABLED)
        
        ttk.Button(welcome_frame, text="Continue to Journal", 
                  command=self.complete_welcome).grid(row=7, column=0, columnspan=2, pady=20)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        welcome_frame.columnconfigure(0, weight=1)
    
    def generate_welcome_prompt(self):
        """Generate a personalized journal prompt based on user's feeling"""
        feeling = self.feeling_text.get("1.0", tk.END).strip()
        
        if not feeling or feeling == "I'm feeling...":
            messagebox.showwarning("Input Required", "Please describe how you're feeling first.")
            return
        
        # Show which method is being used
        if self.use_openai:
            self.generate_btn.config(state='disabled', text="🤖 Generating with AI...")
        else:
            self.generate_btn.config(state='disabled', text="🏠 Generating locally...")
        
        self.root.update()
        
        try:
            prompt = self.generate_journal_prompt(feeling)
            
            # Add a prefix to show the source
            if self.use_openai:
                display_text = f"🤖 AI-Generated Prompt:\n\n{prompt}"
            else:
                display_text = f"🏠 Local Prompt:\n\n{prompt}"
            
            # Display the generated prompt
            self.prompt_display.config(state=tk.NORMAL)
            self.prompt_display.delete("1.0", tk.END)
            self.prompt_display.insert("1.0", display_text)
            self.prompt_display.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate prompt: {str(e)}")
        finally:
            self.generate_btn.config(state='normal', text="Generate My Journal Prompt")

    def generate_journal_prompt(self, feeling, session_context=""):
        """Generate a journal prompt using OpenAI or fallback to local prompts"""
        
        if self.use_openai:
            print("🤖 Attempting to use OpenAI API...")
            try:
                prompt = self.generate_openai_prompt(feeling, session_context)
                print("✅ OpenAI API SUCCESS - Generated AI prompt")
                return prompt
            except Exception as e:
                print(f"❌ OpenAI failed, using fallback: {e}")
                # Fall back to local generation if OpenAI fails
                prompt = self.generate_local_prompt(feeling)
                print("🏠 Using LOCAL prompt generation")
                return prompt
        else:
            print("🏠 Using LOCAL prompt generation (OpenAI disabled)")
            return self.generate_local_prompt(feeling)
    
    # Update the generate_openai_prompt method around line 175:

    def generate_openai_prompt(self, feeling, session_context=""):
        """Generate prompt using OpenAI API"""
        from openai import OpenAI
        
        # Initialize client with your API key
        client = OpenAI(api_key=self.openai_api_key)
        
        system_prompt = """You are a mindful wellness coach specializing in sauna therapy and reflective journaling. 
        Create thoughtful, introspective journal prompts that help people process their emotions and sauna experiences.
        Keep prompts to 1-2 sentences, focused on self-reflection and the mind-body connection during sauna sessions."""
        
        user_prompt = f"""The user is feeling: "{feeling}"
        
        They are about to have or just finished a sauna session. Create a personalized journal prompt that:
        1. Acknowledges their current emotional state
        2. Connects it to their sauna experience 
        3. Encourages meaningful self-reflection
        4. Focuses on the present moment and bodily sensations
        
        Make it personal and thoughtful, not generic."""
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # or "gpt-4" if you have access
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    
    def generate_local_prompt(self, feeling):
        """Fallback local prompt generation"""
        prompts_by_feeling = {
            "tired": [
                "Reflect on what led to your tiredness today. How might the sauna help restore your energy?",
                "Describe the contrast between your current fatigue and how you hope to feel after your sauna session.",
                "What thoughts come to mind when you think about rest and recovery?"
            ],
            "stressed": [
                "What specific stressors are weighing on your mind today? How does the heat help you process them?",
                "Imagine releasing your stress with each breath in the sauna. What would that feel like?",
                "Write about finding calm in the midst of chaos. What does peace mean to you right now?"
            ],
            "excited": [
                "What's energizing you today? How can you channel this positive energy into your sauna practice?",
                "Describe the anticipation you feel. What are you looking forward to most?",
                "How does your excitement transform in the quiet heat of the sauna?"
            ],
            "anxious": [
                "What worries are circling in your mind? How does the sauna create a safe space for you?",
                "Focus on your breathing. What happens to your anxiety when you slow down?",
                "Write about finding stillness within uncertainty. What grounds you?"
            ],
            "peaceful": [
                "Savor this moment of peace. What brought you to this calm state?",
                "How can you carry this tranquility with you beyond your sauna session?",
                "Reflect on the simple pleasures that create contentment in your life."
            ]
        }
        
        # Simple keyword matching
        feeling_lower = feeling.lower()
        selected_prompts = []
        
        for mood, prompt_list in prompts_by_feeling.items():
            if mood in feeling_lower:
                selected_prompts.extend(prompt_list)
        
        # If no specific mood matched, use general prompts
        if not selected_prompts:
            selected_prompts = [
                f"You mentioned feeling '{feeling}'. How does this emotion show up in your body and mind?",
                f"As you prepare for your sauna session, what would you like to explore about feeling '{feeling}'?",
                f"What story does your current emotional state tell? How might the sauna help you write the next chapter?",
                "Reflect on this moment - your thoughts, your body, your hopes for this sauna session.",
                "What would you like to release today? What would you like to cultivate?"
            ]
        
        # Return a random prompt
        return random.choice(selected_prompts) if selected_prompts else "How are you feeling right now, and what brought you to the sauna today?"
    
    def complete_welcome(self):
        """Complete the welcome process and show main app"""
        # Mark first login as completed
        self.cursor.execute('INSERT INTO user_preferences (first_login_completed) VALUES (1)')
        self.conn.commit()
        
        # Clear window and show main app
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.create_main_widgets()
    
    def create_main_widgets(self):
        """Create the main GUI elements"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Sauna Session Journal", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Generate Prompt Button (for existing users)
        prompt_frame = ttk.Frame(main_frame)
        prompt_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        ttk.Button(prompt_frame, text="🤖 Generate Journal Prompt", 
                  command=self.show_prompt_generator).pack(side=tk.LEFT, padx=5)
        
        # Date
        ttk.Label(main_frame, text="Date:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.date_var = tk.StringVar(value=datetime.date.today().strftime("%Y-%m-%d"))
        ttk.Entry(main_frame, textvariable=self.date_var, width=15).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Session details
        ttk.Label(main_frame, text="Duration (minutes):").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.duration_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.duration_var, width=15).grid(row=3, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="Temperature (°C):").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.temp_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.temp_var, width=15).grid(row=4, column=1, sticky=tk.W, pady=5)
        
        # Generated Prompt Display (if any)
        ttk.Label(main_frame, text="Today's Prompt:").grid(row=5, column=0, sticky=(tk.W, tk.N), pady=5)
        self.current_prompt = scrolledtext.ScrolledText(main_frame, width=50, height=3, bg="#f0f0f0")
        self.current_prompt.grid(row=5, column=1, pady=5, padx=(10, 0))
        self.current_prompt.config(state=tk.DISABLED)
        
        # Text areas
        ttk.Label(main_frame, text="Thoughts:").grid(row=6, column=0, sticky=(tk.W, tk.N), pady=5)
        self.thoughts_text = scrolledtext.ScrolledText(main_frame, width=50, height=5)
        self.thoughts_text.grid(row=6, column=1, pady=5, padx=(10, 0))
        
        ttk.Label(main_frame, text="Feelings:").grid(row=7, column=0, sticky=(tk.W, tk.N), pady=5)
        self.feelings_text = scrolledtext.ScrolledText(main_frame, width=50, height=5)
        self.feelings_text.grid(row=7, column=1, pady=5, padx=(10, 0))
        
        ttk.Label(main_frame, text="Physical Sensations:").grid(row=8, column=0, sticky=(tk.W, tk.N), pady=5)
        self.physical_text = scrolledtext.ScrolledText(main_frame, width=50, height=4)
        self.physical_text.grid(row=8, column=1, pady=5, padx=(10, 0))
        
        # Rating
        ttk.Label(main_frame, text="Overall Rating (1-10):").grid(row=9, column=0, sticky=tk.W, pady=5)
        self.rating_var = tk.StringVar()
        rating_combo = ttk.Combobox(main_frame, textvariable=self.rating_var, 
                                   values=list(range(1, 11)), width=12)
        rating_combo.grid(row=9, column=1, sticky=tk.W, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=10, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Save Entry", command=self.save_entry).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Form", command=self.clear_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="View Entries", command=self.view_entries).pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def show_prompt_generator(self):
        """Show prompt generator dialog"""
        prompt_window = tk.Toplevel(self.root)
        prompt_window.title("Generate Journal Prompt")
        prompt_window.geometry("500x400")
        prompt_window.transient(self.root)
        prompt_window.grab_set()
        
        frame = ttk.Frame(prompt_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="How are you feeling right now?", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        feeling_entry = scrolledtext.ScrolledText(frame, width=50, height=4)
        feeling_entry.pack(pady=5)
        feeling_entry.insert("1.0", "I'm feeling...")
        
        def generate_and_use():
            feeling = feeling_entry.get("1.0", tk.END).strip()
            if feeling and feeling != "I'm feeling...":
                try:
                    prompt = self.generate_journal_prompt(feeling)
                    
                    # Update the main form's prompt display
                    self.current_prompt.config(state=tk.NORMAL)
                    self.current_prompt.delete("1.0", tk.END)
                    self.current_prompt.insert("1.0", prompt)
                    self.current_prompt.config(state=tk.DISABLED)
                    
                    # Store the prompt for saving with the entry
                    self.generated_prompt = prompt
                    
                    prompt_window.destroy()
                    messagebox.showinfo("Prompt Generated", "Your personalized journal prompt has been created!")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to generate prompt: {str(e)}")
            else:
                messagebox.showwarning("Input Required", "Please describe how you're feeling.")
        
        ttk.Button(frame, text="Generate Prompt", command=generate_and_use).pack(pady=20)
        ttk.Button(frame, text="Cancel", command=prompt_window.destroy).pack()
    
    def save_entry(self):
        """Save journal entry to database"""
        try:
            # Get the current prompt if any
            current_prompt = getattr(self, 'generated_prompt', '') or self.current_prompt.get("1.0", tk.END).strip()
            
            # Insert into database
            self.cursor.execute('''
                INSERT INTO journal_entries 
                (date, session_duration, temperature, thoughts, feelings, physical_sensations, overall_rating, generated_prompt)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.date_var.get(),
                int(self.duration_var.get()) if self.duration_var.get() else None,
                int(self.temp_var.get()) if self.temp_var.get() else None,
                self.thoughts_text.get("1.0", tk.END).strip(),
                self.feelings_text.get("1.0", tk.END).strip(),
                self.physical_text.get("1.0", tk.END).strip(),
                int(self.rating_var.get()) if self.rating_var.get() else None,
                current_prompt
            ))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Journal entry saved successfully!")
            self.clear_form()
            
        except ValueError as e:
            messagebox.showerror("Error", "Please enter valid numbers for duration, temperature, and rating")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save entry: {str(e)}")
    
    def clear_form(self):
        """Clear all form fields"""
        self.date_var.set(datetime.date.today().strftime("%Y-%m-%d"))
        self.duration_var.set("")
        self.temp_var.set("")
        self.rating_var.set("")
        self.thoughts_text.delete("1.0", tk.END)
        self.feelings_text.delete("1.0", tk.END)
        self.physical_text.delete("1.0", tk.END)
        
        # Clear prompt
        self.current_prompt.config(state=tk.NORMAL)
        self.current_prompt.delete("1.0", tk.END)
        self.current_prompt.config(state=tk.DISABLED)
        self.generated_prompt = ""
    
    def view_entries(self):
        """Open window to view all entries"""
        entries_window = tk.Toplevel(self.root)
        entries_window.title("Journal Entries")
        entries_window.geometry("1000x500")
        
        # Create treeview
        columns = ("Date", "Duration", "Temp", "Rating", "Prompt", "Thoughts")
        tree = ttk.Treeview(entries_window, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(entries_window, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10, padx=(0, 10))
        
        # Load entries
        self.cursor.execute('''
            SELECT date, session_duration, temperature, overall_rating, generated_prompt, thoughts 
            FROM journal_entries ORDER BY date DESC
        ''')
        
        for row in self.cursor.fetchall():
            # Truncate long text for display
            prompt = row[4][:30] + "..." if row[4] and len(row[4]) > 30 else row[4]
            thoughts = row[5][:30] + "..." if row[5] and len(row[5]) > 30 else row[5]
            tree.insert("", tk.END, values=(row[0], row[1], row[2], row[3], prompt, thoughts))
    
    def __del__(self):
        """Close database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = SaunaJournalApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()