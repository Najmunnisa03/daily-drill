import os
import re

def collapse_tags(content):
    # Regex to find {{ ... }} blocks, potentially across multiple lines
    # [\s\S]*? ensures it matches anything including newlines, non-greedily
    def replacer(match):
        tag_content = match.group(1)
        # Collapse all inner whitespace (including newlines) into a single space
        collapsed = " ".join(tag_content.split())
        return f"{{{{ {collapsed} }}}}"
    
    content = re.sub(r"\{\{([\s\S]*?)\}\}", replacer, content)
    
    # Do the same for {% ... %} tags
    def tag_replacer(match):
        tag_content = match.group(1)
        collapsed = " ".join(tag_content.split())
        return f"{{% {collapsed} %}}"
    
    content = re.sub(r"\{%([\s\S]*?)%\}", tag_replacer, content)
    
    return content

def process_templates(directory):
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".html"):
                filepath = os.path.join(root, file)
                print(f"Processing {filepath}...")
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = collapse_tags(content)
                
                if new_content != content:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"Fixed {filepath}")

if __name__ == "__main__":
    template_dir = r"d:\DailyDrillProject\Templates"
    process_templates(template_dir)
