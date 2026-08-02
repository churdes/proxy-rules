#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import sys

# Rule type mapping from Clash classical rule-set to sing-box rule-set source format
RULE_MAPPING = {
    "DOMAIN": "domain",
    "DOMAIN-SUFFIX": "domain_suffix",
    "DOMAIN-KEYWORD": "domain_keyword",
    "DOMAIN-REGEX": "domain_regex",
    "IP-CIDR": "ip_cidr",
    "IP-CIDR6": "ip_cidr",
    "IP-ASN": "ip_asn",
    "PROCESS-NAME": "process_name",
    "PROCESS-PATH": "process_path",
}

def is_hidden(path):
    parts = os.path.normpath(path).split(os.sep)
    return any(p.startswith(".") and p not in [".", ".."] for p in parts)

def parse_clash_yaml(file_path):
    """
    Parse Clash classical rule-set payload YAML file and convert to sing-box rule-set dict.
    """
    categorized_rules = {}

    with open(file_path, "r", encoding="utf-8") as f:
        in_payload = False
        for line in f:
            line_str = line.strip()
            if not line_str:
                continue
            if line_str.startswith("payload:"):
                in_payload = True
                continue
            if not in_payload:
                continue

            # Skip comments
            if line_str.startswith("#"):
                continue

            # Strip leading '- '
            if line_str.startswith("-"):
                line_str = line_str[1:].strip()

            # Skip commented lines after dash
            if line_str.startswith("#"):
                continue
            if "#" in line_str:
                line_str = line_str.split("#")[0].strip()

            parts = [p.strip() for p in line_str.split(",") if p.strip()]
            if len(parts) < 2:
                continue

            rule_type = parts[0].upper()
            rule_val = parts[1]

            if rule_type in RULE_MAPPING:
                target_key = RULE_MAPPING[rule_type]
                if target_key not in categorized_rules:
                    categorized_rules[target_key] = []
                if rule_val not in categorized_rules[target_key]:
                    categorized_rules[target_key].append(rule_val)

    singbox_rule = {}
    for key, values in categorized_rules.items():
        if values:
            singbox_rule[key] = values

    singbox_data = {
        "version": 1,
        "rules": [singbox_rule] if singbox_rule else []
    }

    return singbox_data

def convert_all(base_dir="."):
    singbox_cli = shutil.which("sing-box")

    for root, dirs, files in os.walk(base_dir):
        # Prune hidden directories in-place
        dirs[:] = [d for d in dirs if not d.startswith(".")]

        if is_hidden(root):
            continue

        for file in files:
            if file.endswith(".yaml") or file.endswith(".yml"):
                yaml_path = os.path.join(root, file)
                json_filename = os.path.splitext(file)[0] + ".json"
                json_path = os.path.join(root, json_filename)

                print(f"Converting {yaml_path} -> {json_path}...")
                data = parse_clash_yaml(yaml_path)

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                    f.write("\n")

                if singbox_cli:
                    # Format JSON with sing-box
                    subprocess.run([singbox_cli, "rule-set", "format", json_path, "-w"], check=False)
                    # Compile SRS binary
                    srs_filename = os.path.splitext(file)[0] + ".srs"
                    srs_path = os.path.join(root, srs_filename)
                    subprocess.run([singbox_cli, "rule-set", "compile", json_path, "-o", srs_path], check=False)
                    print(f"  Formatted {json_path} and compiled {srs_path}")

if __name__ == "__main__":
    base_directory = sys.argv[1] if len(sys.argv) > 1 else "."
    convert_all(base_directory)
