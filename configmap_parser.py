#!/usr/bin/env python3
"""
ConfigMap Parser
Converts .env files to Kubernetes ConfigMap YAML with support for nested variable references.
"""

import re
import os
import sys
from typing import Dict, List, Optional
import yaml


class EnvParser:
    """Parse .env files with support for variable references."""

    def __init__(self):
        self.variables: Dict[str, str] = {}
        self.reference_pattern = re.compile(r'\$\{([^}]+)\}')

    def parse_file(self, file_path: str) -> Dict[str, str]:
        """Parse a .env file and resolve all variable references."""
        self.variables.clear()

        if not os.path.exists(file_path):
            raise FileNotFoundError(f".env file not found: {file_path}")

        # First pass: read all variables without resolving references
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_lines = f.readlines()

        # Parse lines and store raw values
        for line_num, line in enumerate(raw_lines, 1):
            line = line.strip()

            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue

            # Parse key=value pairs
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()

                # Remove quotes if present
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]

                self.variables[key] = value
            else:
                print(f"Warning: Invalid line {line_num}: {line}")

        # Second pass: resolve variable references
        resolved_variables = {}
        for key, value in self.variables.items():
            resolved_variables[key] = self._resolve_references(key, value, set())

        return resolved_variables

    def _resolve_references(self, current_key: str, value: str, visited: set) -> str:
        """Recursively resolve variable references in a value."""
        if '${' not in value:
            return value

        # Check for circular references
        if current_key in visited:
            raise ValueError(f"Circular reference detected for variable '{current_key}'")

        visited.add(current_key)

        def replace_reference(match):
            ref_key = match.group(1)

            if ref_key not in self.variables:
                raise ValueError(f"Reference to undefined variable '{ref_key}' in '{current_key}'")

            # Recursively resolve the referenced variable
            ref_value = self.variables[ref_key]
            return self._resolve_references(ref_key, ref_value, visited.copy())

        # Replace all references
        result = self.reference_pattern.sub(replace_reference, value)
        visited.remove(current_key)

        return result


class ConfigMapConverter:
    """Convert parsed environment variables to Kubernetes ConfigMap YAML."""

    def __init__(self, name: str = "env-configmap", namespace: str = "default"):
        self.name = name
        self.namespace = namespace

    def to_configmap(self, variables: Dict[str, str]) -> Dict:
        """Convert variables dictionary to ConfigMap structure."""
        configmap = {
            'apiVersion': 'v1',
            'kind': 'ConfigMap',
            'metadata': {
                'name': self.name,
                'namespace': self.namespace
            },
            'data': variables.copy()
        }

        return configmap

    def to_yaml(self, variables: Dict[str, str]) -> str:
        """Convert variables dictionary to ConfigMap YAML string."""
        configmap = self.to_configmap(variables)
        return yaml.dump(configmap, default_flow_style=False, sort_keys=False)


def main():
    """Main function to handle command line execution."""
    if len(sys.argv) < 2:
        print("Usage: python configmap_parser.py <.env-file> [configmap-name] [namespace]")
        print("Example: python configmap_parser.py .env my-configmap production")
        sys.exit(1)

    env_file = sys.argv[1]
    configmap_name = sys.argv[2] if len(sys.argv) > 2 else "env-configmap"
    namespace = sys.argv[3] if len(sys.argv) > 3 else "default"

    try:
        # Parse .env file
        parser = EnvParser()
        variables = parser.parse_file(env_file)

        # Convert to ConfigMap
        converter = ConfigMapConverter(configmap_name, namespace)
        yaml_output = converter.to_yaml(variables)

        print(yaml_output)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()