#!/usr/bin/env bash
# HY FLIP 화면 전체 다시 만들기 + 스크린샷 (문구·유형 등 공통 설정을 고친 뒤 한 번에 반영)
#   bash scripts/build_all.sh            # HTML 생성 + 확정 화면 스크린샷
#   bash scripts/build_all.sh --no-shots # HTML 만
set -euo pipefail
cd "$(dirname "$0")/.."
for s in build_detail build_home build_home_en build_booking build_apply; do
  python3 "scripts/$s.py"
done
python3 scripts/build_index.py
rm -rf scripts/__pycache__
if [[ "${1:-}" != "--no-shots" ]]; then
  node scripts/shoot.mjs detail/detail-final.html home/home-final.html home/home-en.html \
    booking/booking.html booking/admin.html apply/apply.html index.html
fi
