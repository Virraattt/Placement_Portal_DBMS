import os
import glob

template_dir = r"c:\Users\virat\OneDrive\Desktop\Virat\PROJECTS\DBMS\Placement-Portal\placement\templates"
html_files = glob.glob(os.path.join(template_dir, "**/*.html"), recursive=True)

# skip already updated files
skip_files = ['base.html', 'dashboard.html', 'index.html']

for fpath in html_files:
    if any(s in fpath for s in skip_files):
        continue
        
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Replace card classes
    content = content.replace('card mb-3 shadow-sm', 'card-panel mb-4')
    content = content.replace('card shadow-sm', 'card-panel mb-4')
    content = content.replace('card-header bg-light', 'panel-header border-bottom-0 pb-0')
    content = content.replace('card-body', 'panel-body')
    content = content.replace('card-title', 'panel-title fw-semibold')
    content = content.replace('btn btn-primary', 'btn btn-primary rounded-pill px-4 shadow-sm')
    
    # Page header enhancements 
    content = content.replace('<div class="page-header d-flex justify-content-between align-items-center">',
                              '<div class="d-flex justify-content-between align-items-start mb-4">')
    content = content.replace('<div class="page-header">',
                              '<div class="mb-4">')
    
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(content)
        
print("Dribbble UI migration applied to all admin templates successfully!")
