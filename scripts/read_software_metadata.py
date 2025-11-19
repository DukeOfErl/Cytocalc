#! /usr/bin/env python3
# read software metadata from a png/pdf files and print it

import sys
from PIL import Image
from pypdf import PdfReader
args = sys.argv[1:]

helptext = """
Read software metadata from PNG or PDF files and print it.
Usage: read_software_metadata.py <file1> <file2> ...

Example: read_software_metadata.py plot1.png plot2.pdf
"""

if "-h" in args or "--help" in args or len(args) == 0:
    print(helptext)
    sys.exit(0)
    
for file in args:
    if file.endswith(".png"):
        try:
            img = Image.open(file)
            metadata = img.info
            print(f"{file}: {metadata['Software']}")
        except Exception as e:
            print(f"Error reading PNG file '{file}': {e}")
    elif file.endswith(".pdf"):
        try:
            reader = PdfReader(file)
            metadata = reader.metadata
            print(f"{file}: {metadata.creator}")
        except Exception as e:
            print(f"Error reading PDF file '{file}': {e}")
    else:
        print(f"Unknown file type: '{file}'")
