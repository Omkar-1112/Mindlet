import sys
try:
    import pypdf
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf"])
    import pypdf

reader = pypdf.PdfReader('c:/Users/Mihir/Mindlet_Project/workflow_mindlet_proj.pdf')
text = ""
for page in reader.pages:
    text += page.extract_text() + "\n"

with open('c:/Users/Mihir/Mindlet_Project/workflow_text.md', 'w', encoding='utf-8') as f:
    f.write(text)
print("Extracted text successfully.")
