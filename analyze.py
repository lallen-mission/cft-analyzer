#!/usr/bin/env python3

"""
This script will recursively scan files/folders to locate AWS CloudFormation templates
and do some analysis to determine the complexity of the template in order to assign a 
level of effort for refactoring into another IaC tool such as Terraform/Opentofu.

The output is a basic scoring criteria that I've made up.
 - <=20 == not complex
 - <=50 == somewhat complex
 - <=100 == very complex
 - >=100 == extremely complex
"""

import re
import json
from glob import glob

import yaml


found_templates = []
data_collected = {}
json_templates = glob("**/*.json", recursive=True)
yaml_templates = glob("**/*.yaml", recursive=True)
templates = json_templates + yaml_templates

RED = "\u001b[31m"
GREEN = "\u001b[32m"
YELLOW = "\u001b[33m"
BLUE = "\u001b[34m"
MAGENTA = "\u001b[35m"
CYAN = "\u001b[36m"
WHITE = "\u001b[37m"
BOLD = "\u001b[1m"
RESET = "\u001b[0m"

def score(amt: int):
    if amt <= 20:
        return "not complex"
    elif amt <= 50:
        return "somewhat complex"
    elif amt <= 100:
        return "very complex"
    else:
        return "extremely complex"

def cloudformation_tag_constructor(loader, tag_suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return f"!{tag_suffix} {loader.construct_scalar(node)}"
    elif isinstance(node, yaml.SequenceNode):
        return f"!{tag_suffix} {loader.construct_sequence(node)}"
    elif isinstance(node, yaml.MappingNode):
        return f"!{tag_suffix} {loader.construct_mapping(node)}"
    else:
        raise yaml.constructor.ConstructorError(
            None, None,
            f"cannot construct a {node.tag} from a {type(node)}",
            node.start_mark
        )

yaml.SafeLoader.add_multi_constructor('!', cloudformation_tag_constructor)

print(f"{BOLD}{CYAN}[+] Recursively searching for CloudFormation templates.{RESET}")
for template in templates:
    try:
        with open(template, "r") as f:
            contents = f.readlines()
            for line in contents:
                matched = re.match(".*AWSTemplateFormatVersion.*", line)
                if matched:
                    print(f"{GREEN} - Found CloudFormation string in `{template}`{RESET}")
                    found_templates.append(template)
                    continue
    except Exception as e:
        print(f"error with file: {template}")

print(f"{BOLD}{CYAN}\n[+] Found {len(templates)} templates. Performing analysis.{RESET}")

for template in found_templates:
    contents = {}
    template_data = {
        "resources": [],
        "resource_types": [],
        "parameters": [],
        "score": 0
    }
    data_collected[template] = dict()

    if template.endswith("yaml"):
        with open(template, "r") as f:
            contents = yaml.safe_load(f)
    elif template.endswith("json"):
        with open(template, "r") as f:
            contents = json.loads(f.read())
    else:
        print(f"{BOLD}{RED}[!] Unexpected file extension.{RESET}")
    
    for parameter in contents["Parameters"].keys():
        template_data["parameters"].append(parameter)
        template_data["score"] += 1
    for resource in contents["Resources"]:
        resource_type = contents["Resources"][resource]["Type"]
        template_data["resources"].append(resource)
        template_data["resource_types"].append(resource_type)
        template_data["score"] += 1
        if resource_type.startswith("Custom"):
            template_data["score"] += 10
    
    template_data["score"] += len(template_data["resources"])
    template_data["score"] += len(template_data["parameters"])

    data_collected[template] = template_data

for template in data_collected:
    amt = data_collected[template]["score"]
    print(f"{MAGENTA} - `{template}` score: {amt} ({score(amt)}){RESET}")

with open("results.json", "w") as f:
    f.write(json.dumps(data_collected))