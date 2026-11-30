#!/usr/bin/env bash
# Deliberate failure test for the report (section 6).
#   bash scripts/failure_test.sh break     -> makes one test fail, commits and pushes
#   bash scripts/failure_test.sh restore   -> restores the test, commits and pushes
set -euo pipefail
cd "$(dirname "$0")/.."
file="tests/test_training.py"

case "${1:-}" in
  break)
    grep -q 'MIN_IN_DOMAIN_ACCURACY = 0.8' "$file" || { echo "Threshold 0.8 not found; already broken?"; exit 1; }
    sed -i.bak 's/MIN_IN_DOMAIN_ACCURACY = 0\.8/MIN_IN_DOMAIN_ACCURACY = 0.99/' "$file"
    message="Deliberately break accuracy test (failure demo)" ;;
  restore)
    grep -q 'MIN_IN_DOMAIN_ACCURACY = 0.99' "$file" || { echo "Threshold 0.99 not found; already restored?"; exit 1; }
    sed -i.bak 's/MIN_IN_DOMAIN_ACCURACY = 0\.99/MIN_IN_DOMAIN_ACCURACY = 0.8/' "$file"
    message="Restore accuracy test" ;;
  *)
    echo "Usage: bash scripts/failure_test.sh break|restore"; exit 2 ;;
esac
rm -f "$file.bak"

git add "$file"
git commit -m "$message"
git push
echo "Pushed '$1'. Check the Actions tab and take your screenshots."
