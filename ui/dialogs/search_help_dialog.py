"""Search help dialog with tutorials and examples"""

import tkinter as tk
from tkinter import ttk


class SearchHelpDialog:
    """Dialog showing search help and tutorials"""
    
    def __init__(self, parent):
        """Initialize search help dialog"""
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Search Help & Tutorials")
        self.dialog.geometry("800x600")
        self.dialog.resizable(True, True)
        
        # Make dialog modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def setup_ui(self):
        """Setup the dialog UI"""
        # Main container
        main_frame = ttk.Frame(self.dialog, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(
            main_frame,
            text="Search Help & Examples",
            font=('TkDefaultFont', 14, 'bold')
        )
        title.pack(pady=(0, 15))
        
        # Create notebook for different search types
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Add tabs
        self.create_wildcard_tab(notebook)
        self.create_regex_tab(notebook)
        self.create_lucene_tab(notebook)
        self.create_advanced_tab(notebook)
        
        # Close button
        ttk.Button(main_frame, text="Close", command=self.dialog.destroy).pack()
    
    def create_wildcard_tab(self, notebook):
        """Create wildcard search help tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Wildcard Search")
        
        # Create scrollable text
        text = self.create_scrollable_text(frame)
        
        content = """WILDCARD SEARCH
================

Wildcard search allows you to use special characters to match patterns.

WILDCARD CHARACTERS:
-------------------
*  = Matches any number of characters (including zero)
?  = Matches exactly one character

EXAMPLES:
---------

Email Search:
• *@example.com     → All users with example.com domain
• john*             → Emails starting with "john"
• *smith*           → Emails containing "smith" anywhere
• j?hn@*            → Matches "john@...", "jahn@...", etc.

Name Search:
• John*             → Names starting with "John"
• *Smith            → Names ending with "Smith"
• J*n               → Names starting with J and ending with n
• Mar?              → Names like "Mary", "Mark", "Marc"

COMBINING PATTERNS:
------------------
You can use multiple wildcards in one search:
• *test*@*.com      → Emails with "test" and .com domain
• J*n S*th          → "John Smith", "Jane Seth", etc.

TIPS:
-----
1. Wildcard search is case-insensitive
2. Use * at the beginning and end for "contains" search
3. Use ? when you know the exact length but not the character
4. Leave fields empty to not filter by that field

INCLUSION vs EXCLUSION:
----------------------
• Normal search finds matching items (inclusion)
• To exclude items, use the NOT operator in Lucene mode
• Example: Search for all except test accounts:
  - Switch to Lucene mode
  - Use: NOT email:*test*"""
        
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_regex_tab(self, notebook):
        """Create regex search help tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Regex Search")
        
        text = self.create_scrollable_text(frame)
        
        content = """REGULAR EXPRESSION (REGEX) SEARCH
==================================

Regex provides powerful pattern matching using special syntax.

COMMON REGEX PATTERNS:
---------------------
.   = Any single character
.*  = Any number of characters
^   = Start of string
$   = End of string
[]  = Character class
|   = OR operator
()  = Grouping
\\d  = Any digit (0-9)
\\w  = Any word character (a-z, A-Z, 0-9, _)
\\s  = Any whitespace
+   = One or more
?   = Zero or one
{n} = Exactly n times

EMAIL EXAMPLES:
--------------
^john            → Emails starting with "john"
smith$           → Emails ending with "smith"
^[a-z]+@         → Emails with only lowercase before @
\\d+@            → Emails with numbers before @
^(john|jane)     → Emails starting with john OR jane
@(gmail|yahoo)   → Gmail or Yahoo emails
^[^@]+@[^@]+$    → Valid email format

NAME EXAMPLES:
-------------
^John            → Names starting with "John"
Smith$           → Names ending with "Smith"
^[A-Z][a-z]+     → Names with proper capitalization
\\s              → Names containing spaces
^[A-Z]\\w{3,}    → Names starting with capital, min 4 chars

ADVANCED PATTERNS:
-----------------
Email with specific domains:
• ^[a-zA-Z0-9._%+-]+@(company|test)\\.com$

Names with middle initial:
• ^[A-Z][a-z]+ [A-Z]\\. [A-Z][a-z]+$

Phone-like patterns in name field:
• \\d{3}-\\d{3}-\\d{4}

TIPS:
-----
1. Regex is case-sensitive by default
2. Use .* for "any characters"
3. Escape special characters with \\
4. Test your regex patterns carefully
5. Use () for grouping and | for alternatives

COMMON MISTAKES:
---------------
• Forgetting to escape dots: use \\. for literal dot
• Using * alone (use .* for "any characters")
• Not anchoring patterns (use ^ and $ when needed)"""
        
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_lucene_tab(self, notebook):
        """Create Lucene query help tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Lucene Query")
        
        text = self.create_scrollable_text(frame)
        
        content = """LUCENE QUERY SYNTAX
===================

Lucene provides the most powerful search with field-specific queries and boolean operators.

BASIC SYNTAX:
------------
field:value           → Search specific field
field:"value"         → Exact phrase search
field:*               → Field exists
-field:value          → Exclude matches (NOT)

FIELD NAMES:
-----------
• email              → User's email address
• name               → User's full name
• created_at         → Account creation date
• last_login         → Last login date
• email_verified     → Email verification status
• blocked            → Account blocked status
• user_id            → User's unique ID

OPERATORS:
---------
AND     → Both conditions must match
OR      → Either condition must match
NOT     → Exclude matches
+       → Must include
-       → Must not include
()      → Grouping

WILDCARD IN LUCENE:
------------------
*       → Multiple characters
?       → Single character

EXAMPLES:
--------

Basic Searches:
• email:john@example.com        → Exact email
• name:"John Smith"              → Exact name
• email:*@gmail.com             → All Gmail users
• name:John*                    → Names starting with John

Boolean Searches:
• email:*@company.com AND created_at:[2024-01-01 TO *]
  → Company emails created after Jan 1, 2024

• name:John OR name:Jane
  → Users named John or Jane

• email:*@test.com NOT blocked:true
  → Test emails that aren't blocked

Date Range Searches:
• created_at:[2024-01-01 TO 2024-12-31]
  → Created in 2024

• last_login:[* TO 2024-01-01]
  → Last login before 2024

• created_at:[NOW-30DAYS TO *]
  → Created in last 30 days

INCLUSION & EXCLUSION:
---------------------

Include only specific items:
• email:*@company.com OR email:*@partner.com
  → Only company and partner emails

Exclude specific items:
• NOT email:*test*
  → Exclude test accounts

• -email:*@temp.com
  → Exclude temporary emails

• email:* NOT (email:*test* OR email:*demo*)
  → All emails except test and demo

Complex Queries:
• (email:*@company.com OR email:*@partner.com) AND email_verified:true AND NOT blocked:true
  → Verified, non-blocked company/partner users

• name:* AND NOT name:"" AND created_at:[2024-01-01 TO *]
  → Users with names, created in 2024

SPECIAL CHARACTERS:
------------------
Escape these with \\:
+ - && || ! ( ) { } [ ] ^ " ~ * ? : \\

TIPS:
-----
1. Use quotes for exact phrases
2. Use parentheses for complex logic
3. Field names are case-sensitive
4. Values are usually case-insensitive
5. Use NOT or - for exclusions
6. Combine multiple conditions with AND/OR"""
        
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_advanced_tab(self, notebook):
        """Create advanced search techniques tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Advanced Techniques")
        
        text = self.create_scrollable_text(frame)
        
        content = """ADVANCED SEARCH TECHNIQUES
==========================

COMBINING SEARCH TYPES:
----------------------
While you can't mix search types directly, you can:
1. Use Wildcard for simple patterns
2. Switch to Regex for complex patterns
3. Use Lucene for field-specific searches

INCLUSION STRATEGIES:
--------------------

Find specific user groups:
• Domain-based: *@company.com OR *@partner.com
• Role-based: name:*Admin* OR name:*Manager*
• Date-based: created_at:[2024-01-01 TO *]
• Status-based: email_verified:true AND NOT blocked:true

EXCLUSION STRATEGIES:
--------------------

Exclude unwanted accounts:
• Test accounts: NOT email:*test*
• Temporary: NOT email:*temp*
• Blocked: NOT blocked:true
• Unverified: NOT email_verified:false

Combined exclusion:
• NOT (email:*test* OR email:*demo* OR email:*temp*)

PRACTICAL EXAMPLES:
------------------

1. Find Active Production Users:
   Lucene: email_verified:true AND NOT blocked:true AND NOT email:*test*

2. Find Dormant Accounts:
   Lucene: last_login:[* TO NOW-90DAYS] AND NOT blocked:true

3. Find Recent Signups:
   Lucene: created_at:[NOW-7DAYS TO *]

4. Find Specific Team Members:
   Wildcard: *@engineering.company.com
   OR
   Lucene: email:*@engineering.company.com OR email:*@design.company.com

5. Find Problem Accounts:
   Lucene: (email_verified:false AND created_at:[* TO NOW-30DAYS]) OR blocked:true

6. Audit External Users:
   Lucene: NOT email:*@company.com AND email_verified:true

SEARCH WORKFLOW:
---------------

1. Start Simple:
   - Use Wildcard for basic patterns
   - Test with a small result set

2. Refine Results:
   - Add more conditions
   - Switch to Lucene for complex logic

3. Exclude Unwanted:
   - Use NOT to remove test accounts
   - Filter by status or date

4. Verify Results:
   - Check the filtered count
   - Sort by different columns
   - Export a sample for review

PERFORMANCE TIPS:
----------------

1. Specific is Faster:
   - email:john@example.com (fast)
   - email:*john* (slower)
   - name:* (slowest)

2. Use Field Queries:
   - Lucene field queries are optimized
   - Better than wildcard on all fields

3. Limit Date Ranges:
   - Smaller ranges = faster results
   - Use relative dates (NOW-30DAYS)

COMMON USE CASES:
----------------

Customer Support:
• Find user by partial email: *partialname*
• Find recent issues: created_at:[NOW-1DAY TO *] AND blocked:true

Security Audit:
• Unverified old accounts: email_verified:false AND created_at:[* TO NOW-30DAYS]
• Multiple failed logins: (check logs, not in user search)

Data Cleanup:
• Test accounts: email:*test* OR email:*demo*
• Duplicate domains: email:*@oldcompany.com

Migration:
• Users to migrate: email:*@oldomain.com AND email_verified:true
• Exclude already migrated: NOT user_metadata.migrated:true

SAVING SEARCHES:
---------------
For frequently used searches:
1. Document your query patterns
2. Save in a text file
3. Copy/paste when needed
4. Consider creating saved search presets"""
        
        text.insert('1.0', content)
        text.config(state='disabled')
    
    def create_scrollable_text(self, parent):
        """Create a scrollable text widget"""
        # Create frame for text and scrollbar
        text_frame = ttk.Frame(parent)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create text widget
        text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=('TkFixedFont', 10),
            padx=10,
            pady=10
        )
        
        # Create scrollbar
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        
        # Pack widgets
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        return text