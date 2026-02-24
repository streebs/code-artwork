from pathlib import Path
import re

DIRECTORY = '' ## add path to doom source code :)
IGNORE = ['d_french.h', 'LICENSE.TXT', 'README.TXT', 'ChangeLog', 'FILES', 'FILES2', 'Makefile', 'README.asm', 'README.b', 'README.book', 'README.gl', 'README.sound', 'TODO', 'tables.c', 'd_englsh.h']
IGNORE_DIRS = ['.git','CVS','node_modules', '__pycache__', '.venv']

path = Path(DIRECTORY)

def clean_up(content: str):
    style_ptrn = r'// Emacs style mode select   -\*- C\+\+ -\*- \n'
    license_ptrn = r'//-----------------------------------------------------------------------------\n(//.*\n)*//-----------------------------------------------------------------------------\n'
    empty_comm_ptrn = r'//\n'

    comm_ptrn = r'//(.*)$'
    replacement = r'/*\1*/'
    
    content = re.sub(style_ptrn, '', content)
    content = re.sub(license_ptrn, '', content)
    content = re.sub(empty_comm_ptrn, '', content)
    content = re.sub(comm_ptrn, replacement, content, flags=re.MULTILINE)
    content = re.sub(r'\n', ' ', content)
    content = re.sub(r'\s+', ' ', content)
    

    return content

import os

def process_files_in_directory(directory):
    """
    Recursively read all files in directory and subdirectories,
    excluding files in IGNORE list.
    """
    start = True
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for filename in files:
            # Skip files in the IGNORE list
            if filename in IGNORE:
                continue
            
            filepath = os.path.join(root, filename)
            
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"Reading: {filepath}")
                    processed = clean_up(content)
                    print("-" * 80)
            except UnicodeDecodeError:
                # Handle binary files
                print(f"Skipping binary file: {filepath}")
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
            if start:
                start = False
                with open('.\\doom.c', 'w') as f:
                    f.write(processed)
            else:
                with open('.\\doom.c', 'a') as f:
                    f.write(processed)


def test():
    processed = ''
    with open('C:\\Users\\stree\\projects\\DOOM\\linuxdoom-1.10\\f_finale.h', 'r') as f:
        content = f.read()
        processed = clean_up(content)

    with open ('.\\test.h', 'w') as f:
        f.write(processed)

process_files_in_directory(DIRECTORY)



