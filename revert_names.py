import glob
paths = glob.glob('placement/routes/*.py')
for p in paths:
    with open(p, 'r', encoding='utf-8') as f: content = f.read()
    if \"CONCAT(s.first_name, ' ', s.last_name) as student_name\" in content or \"CONCAT(sd.first_name, ' ', sd.last_name) as student_name\" in content:
        content = content.replace(\"CONCAT(s.first_name, ' ', s.last_name) as student_name\", 's.name as student_name')
        content = content.replace(\"CONCAT(sd.first_name, ' ', sd.last_name) as student_name\", 'sd.name as student_name')
        with open(p, 'w', encoding='utf-8') as f: f.write(content)
        print('Reverted ' + p)
