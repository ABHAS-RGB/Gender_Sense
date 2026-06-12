import os
import glob
import re

replacements = {
    r'href="indexmain\.html"': 'href="{{ url_for(\'home\') }}"',
    r'href="index\.html"': 'href="{{ url_for(\'home\') }}"',
    r'href="about\.html"': 'href="{{ url_for(\'about\') }}"',
    r'href="resource\.html"': 'href="{{ url_for(\'resources\') }}"',
    r'href="resources\.html"': 'href="{{ url_for(\'resources\') }}"',
    r'href="gloassry\.html"': 'href="{{ url_for(\'glossary\') }}"',
    r'href="glossary\.html"': 'href="{{ url_for(\'glossary\') }}"',
    r'href="satndalonequize%20page\.html"': 'href="{{ url_for(\'quiz\') }}"',
    r'href="satndalonequize page\.html"': 'href="{{ url_for(\'quiz\') }}"',
    r'href="quiz-standalone\.html"': 'href="{{ url_for(\'quiz\') }}"',
    r'href="contact\.html"': 'href="{{ url_for(\'contact\') }}"',
}

files = glob.glob('templates/*.html')
for f in files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    for old, new in replacements.items():
        content = re.sub(old, new, content)
        
    with open(f, 'w', encoding='utf-8') as file:
        file.write(content)

print("Replacement complete.")
