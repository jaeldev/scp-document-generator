# Copyright (C) 2026 jaeldev
# SPDX-License-Identifier: GPL-3.0-only

# No AI here

from docxtpl import DocxTemplate
from docx.opc.exceptions import PackageNotFoundError
from pathlib import Path

import argparse
import sys

# Argument parser parses the arguments of course
parser = argparse.ArgumentParser(
    description="SCP Document Generator licensed under GPLv3"
)

parser.add_argument("-i", "--item", required=True,
                    help="SCP item designation (e.g. SCP-173)")
parser.add_argument("-c", "--object-class", required=True,
                    help="Object classification (e.g. Safe, Euclid, Keter)")
parser.add_argument("-l", "--clearance", type=int, required=True,
                    help="Required security clearance level")
parser.add_argument("-s", "--containment", required=True,
                    help="Special Containment Procedures")
parser.add_argument("-d", "--description", required=True,
                    help="Description of the anomalous object or entity")
parser.add_argument("-p", "--photo",
                    help="Path to the SCP photograph")
parser.add_argument("-o", "--output", default="output.docx",
                    help="Output document path (default: %(default)s)")

# Exit code 0 and print the usage message if no argument is provided
if len(sys.argv) == 1:
    parser.print_help()
    sys.exit(0)

args = parser.parse_args()

try:
    doc = DocxTemplate("templates/scp-temp.docx")
    doc.init_docx()
except PackageNotFoundError:
    parser.error("Template file not found or invalid")
    
if args.photo is not None:
    if not Path(args.photo).is_file():
        parser.error("Photo file does not exist")

context = {
    "item": args.item,
    "class": args.object_class,
    "scp": args.containment,
    "desc": args.description,
    "cl": args.clearance,
}

output = Path(args.output)

# Check if the user added extensions or not, then add them if they didn't
if output.suffix.lower() != ".docx":
    output = output.with_name(output.name + ".docx")

try:
    if args.photo:
    	doc.replace_pic("Picture 127", args.photo)
    doc.render(context, autoescape=True)
    doc.save(output)
except (OSError, ValueError) as e:
    parser.error(f"Cannot save document: {e}")
