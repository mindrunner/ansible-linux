#!/usr/bin/env bash
# Runs the checks CI runs. Needs ansible-core and tests/requirements.txt.
set -euo pipefail
cd "$(dirname "$0")/.."

build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT

# Ansible sees only the dependencies and, further down, the built archive.
export ANSIBLE_COLLECTIONS_PATH="$build/collections"
# Skips the collections that the ansible Python package brings along.
export ANSIBLE_COLLECTIONS_SCAN_SYS_PATH=false
ansible-galaxy collection install --no-deps -r tests/requirements.yaml -p "$build/collections"

# Without --offline it installs the dependencies in galaxy.yml from Galaxy.
ansible-lint --offline
python3 tests/check_roles.py
python3 -m pytest -q tests/unit

ansible-galaxy collection build --output-path "$build"
# Fails when tests/requirements.yaml does not satisfy the dependencies in galaxy.yml.
ansible-galaxy collection install --offline "$build"/*.tar.gz

python3 tests/all_roles_play.py > "$build/all-roles.yaml"
ansible-playbook --syntax-check --inventory localhost, "$build/all-roles.yaml"
