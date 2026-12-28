# jojinick — Antigravity 프로젝트 안내 (`AGENTS.md`)

이 저장소는 조피디님의 브랜드·홈페이지 프로젝트 작업 공간입니다.

## 기본 규칙
- 모든 사용자 설명과 소통은 **쉬운 한국어**로 진행합니다(초보자도 이해할 수 있게 전문 용어는 풀어서 설명).
- API 키나 시크릿(`.env.local`, `OPENAI_API_KEY`, Supabase/토스 키 등)은 절대 코드에 직접 쓰거나 Git에 커밋하지 않습니다.
- 기존 `.claude/skills/` 폴더는 Claude Code 호환을 위해 유지하며, Antigravity용 스킬은 `.agents/skills/`에 동기화되어 있습니다.

## 주요 문서
- 프로젝트 개요: `README.md`
- 양주 무인 반찬가게 「온담찬」 실행 계획: `docs/PLAN.md`, `docs/plans/PLAN_ondamchan-site.md`
- Next.js 사이트 규칙: `site/AGENTS.md`

## 포함된 스킬 (`.agents/skills/`)
- `homepage-builder-kr`: 한국어 홈페이지/랜딩/이커머스 기획 인터뷰 → Next.js + Supabase + 토스페이먼츠 v2 결제 + Vercel 배포
- `feature-planner`: 단계별 실행 계획 수립 및 Quality Gate 점검 (`homepage-builder-kr` Phase 2.5에서 사용)
- `hyflip-images`: HY FLIP 디자인 시안 실사 이미지 생성·검토·저장 자동화
