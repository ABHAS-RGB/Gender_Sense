import os
import glob
import re

files = glob.glob('templates/*.html')
for f in files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # We want to insert Scenarios and Certificate before the closing </ul> of .nav-links
    # Since we can't be sure of exact spacing, we can find the Quiz link and insert after it.
    
    new_links = '''<li><a href="{{ url_for('scenarios') }}">Scenarios</a></li>
                   <li><a href="{{ url_for('certificate') }}">Certificate</a></li>'''
                   
    # Find Quiz link and insert
    quiz_pattern = re.compile(r'(<li><a href="\{\{\s*url_for\(\'quiz\'\)\s*\}\}"[^>]*>Quiz</a></li>)', re.IGNORECASE)
    
    # Check if we already added it to prevent duplicates
    if 'url_for(\'scenarios\')' not in content:
        content = quiz_pattern.sub(r'\1\n' + new_links, content)
        
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)

print("Navigation update complete.")
