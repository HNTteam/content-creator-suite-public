#!/usr/bin/env bash
# Bộ cài 1 lệnh cho Content Creator (macOS / Linux): bash install.sh [--offline] [--video-suite <dir>] [--skip-system]
# 1) Kiểm tra Node >= 18, thiếu thì tự cài
# 2) Chạy install.mjs (tự cài Python/Git nếu thiếu, tìm bộ Edit, nối skill, kiểm tra lại)
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

node_major() {
  if command -v node >/dev/null 2>&1; then node -v | sed -E 's/^v([0-9]+).*/\1/'; else echo 0; fi
}

if [ "$(node_major)" -lt 18 ]; then
  echo "[bootstrap] Chưa có Node.js >= 18 — đang cài Node LTS..."
  if [ "$(uname)" = "Darwin" ] && command -v brew >/dev/null 2>&1; then
    brew install node
  elif command -v apt-get >/dev/null 2>&1; then
    SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
    curl -fsSL https://deb.nodesource.com/setup_lts.x | $SUDO -E bash -
    $SUDO apt-get install -y nodejs
  elif command -v dnf >/dev/null 2>&1; then
    SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
    $SUDO dnf install -y nodejs
  else
    echo "[bootstrap] Không tìm thấy brew/apt/dnf. Cài Node LTS tại https://nodejs.org rồi chạy lại."
    echo "KẾT QUẢ: CẦN XỬ LÝ: chưa có Node.js, làm theo dòng [bootstrap] ở trên."
    exit 1
  fi
fi

echo "[bootstrap] Node $(node -v) OK — chạy install.mjs..."
if [ "${SUITE_ENTRY:-}" = "setup" ]; then node "$SCRIPT_DIR/scripts/setup.mjs" "$@"; else node "$SCRIPT_DIR/install.mjs" "$@"; fi
