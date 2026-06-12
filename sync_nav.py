import os
import glob
import re

# Read the reference navigation block from index.html
with open('templates/index.html', 'r', encoding='utf-8') as f:
    index_content = f.read()

# Extract the <nav> block
nav_match = re.search(r'<nav>.*?</nav>', index_content, re.DOTALL)
if not nav_match:
    print("Could not find <nav> block in index.html")
    exit(1)

nav_block = nav_match.group(0)

# Get all html files
html_files = glob.glob('templates/*.html')

for filepath in html_files:
    if filepath.endswith('index.html'):
        continue
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Replace the existing <nav> block with the one from index.html
    # Some files might have different spacing, but re.DOTALL handles newlines
    new_content = re.sub(r'<nav>.*?</nav>', nav_block, content, flags=re.DOTALL)
    
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated navigation in {filepath}")
    else:
        print(f"No changes needed for {filepath}")

print("Navigation sync complete.")
