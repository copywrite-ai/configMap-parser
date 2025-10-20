# ConfigMap Parser

A Python utility to convert `.env` files to Kubernetes ConfigMap YAML with support for nested variable references.

## Features

- ✅ Parse standard `.env` files (key=value format)
- ✅ Support for variable references using `${VARIABLE}` syntax
- ✅ Multi-level nested references (variables can reference other variables)
- ✅ Automatic detection of circular references
- ✅ Handle quoted and unquoted values
- ✅ Generate valid Kubernetes ConfigMap YAML
- ✅ Custom ConfigMap name and namespace support

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python3 configmap_parser.py <env-file> [configmap-name] [namespace]
```

### Examples

1. **Basic conversion with default settings:**
   ```bash
   python3 configmap_parser.py .env
   ```

2. **Custom ConfigMap name and namespace:**
   ```bash
   python3 configmap_parser.py .env my-app-config production
   ```

3. **Save output to file:**
   ```bash
   python3 configmap_parser.py .env my-app-config production > configmap.yaml
   ```

## Variable Reference Syntax

The parser supports `${VARIABLE}` references that can be nested at multiple levels:

```env
# Basic variables
APP_NAME=my-application
DOMAIN=example.com

# Nested references
DB_NAME=${APP_NAME}_db
API_URL=https://api.${DOMAIN}
FULL_URL=${API_URL}/v1

# Multi-level nesting
BASE_URL=https://${DOMAIN}
ENVIRONMENT=production
S3_BUCKET=${ENVIRONMENT}-${APP_NAME}-storage
```

## Input Example

Create a `.env` file like this:

```env
# Application settings
APP_NAME=my-app
VERSION=1.0.0

# Database configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=${APP_NAME}_db
DB_URL=postgresql://${DB_HOST}:${DB_PORT}/${DB_NAME}

# URLs
BASE_DOMAIN=example.com
APP_URL=https://www.${BASE_DOMAIN}
API_URL=https://api.${BASE_DOMAIN}
```

## Output Example

The parser will generate a Kubernetes ConfigMap like this:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: env-configmap
  namespace: default
data:
  APP_NAME: my-app
  VERSION: 1.0.0
  DB_HOST: localhost
  DB_PORT: '5432'
  DB_NAME: my-app_db
  DB_URL: postgresql://localhost:5432/my-app_db
  BASE_DOMAIN: example.com
  APP_URL: https://www.example.com
  API_URL: https://api.example.com
```

## Error Handling

The parser includes comprehensive error handling for:

- **Missing files**: Clear error if `.env` file doesn't exist
- **Undefined references**: Error when a variable references a non-existent variable
- **Circular references**: Detection and error reporting for circular dependencies
- **Invalid syntax**: Warning for malformed lines (ignored but doesn't stop processing)

## Advanced Features

### Circular Reference Detection

The parser detects circular references like:

```env
VAR1=${VAR2}
VAR2=${VAR1}
```

This will result in an error: `Circular reference detected for variable 'VAR1'`

### Multi-level Nesting

Variables can reference other variables that themselves contain references:

```env
LEVEL1=base
LEVEL2=${LEVEL1}-middle
LEVEL3=${LEVEL2}-top
# Result: LEVEL3 = base-middle-top
```

## License

This project is open source and available under the MIT License.