import glob
import re

files = glob.glob('templates/*.html')
for f in files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Replace the duplicate logo before <nav>
    pattern = re.compile(r'\s*<div class="logo">\s*<h1>GenderSense</h1>\s*</div>\s*<nav>', re.MULTILINE)
    new_content = pattern.sub('\n        <nav>', content)
    
    if new_content != content:
        with open(f, 'w', encoding='utf-8') as file:
            file.write(new_content)
        print(f"Fixed {f}")
