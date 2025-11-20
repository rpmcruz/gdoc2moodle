###################### CLIPBOARD ######################

import subprocess, sys
result = subprocess.run(['xclip', '-selection', 'clipboard', '-t', 'text/html', '-o'], capture_output=True, text=True)
if result.returncode != 0:
    print('Clipboard:', result.stderr)
    sys.exit(1)
html = result.stdout

###################### PARSE TEXT ######################

def strip_attributes(el):
    # to simplify, eliminate all attributes
    # e.g., <h3 id="xxx">Title</h3> becomes <h3>Title</h3>
    el.attrib.clear()
    for child in el.iterdescendants():
        child.attrib.clear()
    return el

def get_block_elements(root):
    # gdoc has does weird stuff like <b><h3>title</h3></b>. This should make it more resilient by extracting all block elements.
    block_tags = {'h1', 'h2', 'h3', 'h4', 'h5', 'p', 'div', 'ul', 'ol', 'table'}
    return [el for el in root.iter() if el.tag in block_tags]

import lxml.html, lxml.etree
tree = lxml.html.fromstring(html)
blocks = get_block_elements(strip_attributes(tree))
exercise = None
exercises = []
for el in blocks:
    if el.tag == 'h2':
        category = el.text_content()
    elif el.tag == 'h3':
        if exercise != None:
            exercises.append(exercise)
        exercise = {'title': el.text_content()}
    elif el.tag in 'ul':
        for child in el:
            child.tag = 'div'
        exercise['correct_answer'] = lxml.etree.tostring(el[0], encoding='unicode')
        exercise['wrong_answers'] = [lxml.etree.tostring(li, encoding='unicode') for li in el[1:]]
    elif el.tag[0] != 'h':
        exercise['prompt'] = exercise.get('prompt', '') + lxml.etree.tostring(el, encoding='unicode')
if exercise != None:
    exercises.append(exercise)

###################### TEMPLATES ######################

from jinja2 import Template
with open('question_template.xml') as t:
    question_template = Template(t.read())
with open('quiz_template.xml') as t:
    quiz_template = Template(t.read())

quiz = [question_template.render(exercise) for exercise in exercises]
print(quiz_template.render(category=category, quiz=quiz))
