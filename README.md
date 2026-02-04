# AWS Instance Profile Lookup

A utility library for looking up AWS IAM roles attached to EC2 instance profiles. This tool helps resolve the actual IAM role ARN associated with instance profiles registered in a workspace.

## Overview

When working with AWS instance profiles, the IAM role name may differ from the instance profile name. This library provides functionality to:

- List instance profiles from a workspace
- Resolve the actual IAM role ARN for each instance profile
- Handle cases where role information is not directly provided

## Installation

```bash
cd aws_instance_profile_lookup
pip install -e ".[dev]"
```

## Usage

```python
from aws_lookup import AWSResources, AWSResourcePermissions, WorkspaceClient

# Create AWS resources handler
aws = AWSResources("your-aws-profile")

# Create workspace client with instance profiles
ws = WorkspaceClient(instance_profiles=[...])

# Get resolved instance profiles
permissions = AWSResourcePermissions(ws, aws)
profiles = permissions.get_instance_profiles()

for profile in profiles:
    print(f"Instance Profile: {profile.instance_profile_arn}")
    print(f"Role Name: {profile.role_name}")
    print(f"Role ARN: {profile.iam_role_arn}")
```

## Running Tests

```bash
cd aws_instance_profile_lookup
pip install -e ".[dev]"
pytest tests/ -v
```

## Project Structure

```
aws_instance_profile_lookup/
├── README.md
├── pyproject.toml
├── src/
│   └── aws_lookup/
│       ├── __init__.py
│       ├── aws_resources.py
│       └── resource_permissions.py
└── tests/
    ├── __init__.py
    └── test_instance_profiles.py
```
