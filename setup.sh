#!/usr/bin/env bash
# Cài mới hoặc cập nhật bộ Content (macOS / Linux): bash setup.sh [--with-edit] [--offline]
SUITE_ENTRY=setup exec bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/install.sh" "$@"
