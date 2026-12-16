"""교수 제작 신청서 프로토타입 → apply/apply.html

흐름: 신청자 정보 → 강의 정보(강의계획서) → 제작 희망(유형·차시·AI 서비스·수업 활동 계획)
      → AI 사전 점검(필수 항목·지원 대상·차시 수·일정·플립러닝 설계) → 제출
      → 접수 메일 · 시트 자동 기록 · 담당 PD 배정 · 12.10 선정 발표
수집 항목은 제안서 원칙(성명·소속·연락처·과목 최소 수집)을 따름. 화면의 값은 모두 예시입니다.
  python scripts/build_apply.py
"""

from pathlib import Path

from build_booking import CSS_BOOK, TYPES
from build_detail import CSS_A, CSS_DK
from build_home import CSS_HOME, footer, nav
from site_kit import C, IMG_JS, head, icon, img

OUT = Path(__file__).resolve().parent.parent / "apply"

COLLEGES = ["경영대학", "경제금융대학", "공과대학", "국제학부", "사범대학", "사회과학대학", "예술체육대학",
            "의과대학", "인문과학대학", "자연과학대학", "정책과학대학"]
AI_SERVICES = [("cc", "AI 자막 (한/영)", True), ("mic", "AI 다국어 더빙", False),
               ("doc", "요약 · 퀴즈 자동 생성", True), ("chapters", "챕터 자동 분할", True)]

CSS_APPLY = """
.types{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.types label{border:1px solid #cfd6e1;padding:12px 14px;cursor:pointer;display:flex;gap:10px;align-items:flex-start;font-size:14px;background:#fff}
.types label small{display:block;color:var(--muted);font-size:12px}
.types label:has(input:checked){border-color:var(--hy);background:#F1F6FC;box-shadow:inset 0 0 0 1px var(--hy)}
.types input{margin-top:4px;accent-color:var(--hy)}
.svc{display:flex;flex-wrap:wrap;gap:8px}
.svc label{display:flex;align-items:center;gap:6px;border:1px solid #cfd6e1;padding:8px 12px;font-size:14px;cursor:pointer;background:#fff}
.svc label:has(input:checked){border-color:var(--hy);color:var(--hy);background:#F1F6FC}
.svc input{accent-color:var(--hy)}
.full{grid-column:1/-1}
.hint{font-size:12px;color:var(--muted);margin-top:4px}
.agree{display:flex;gap:10px;align-items:flex-start;font-size:14px;padding:10px 0;border-bottom:1px dashed var(--line)}
.agree input{margin-top:5px;accent-color:var(--hy)}
.agree small{display:block;color:var(--muted);font-size:12px}
.prog{height:6px;background:rgba(255,255,255,.15);margin:4px 0 14px}
.prog i{display:block;height:100%;background:var(--gold);transition:.3s}
.plan{list-style:none;font-size:13px;color:#c9d5e5;margin:0 0 14px;border-top:1px solid rgba(255,255,255,.12)}
.plan li{display:grid;grid-template-columns:64px 1fr;gap:8px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.08)}
.plan b{color:#E2C77F;font-weight:700}
.rcpt{font:700 13px var(--sans);color:var(--hy);background:#F1F6FC;padding:8px 12px;display:inline-block;margin:6px 0 4px}
@media (max-width:1000px){.types{grid-template-columns:1fr}}
"""

APPLY_JS = """<script>
const $ = id => document.getElementById(id);
const REQ = ['name','college','dept','phone','email','course','syl','plan','agree1'];
function val(id){ const e = $(id); if (!e) return ''; if (e.type === 'checkbox') return e.checked ? '1' : '';
  if (e.classList.contains('drop')) return e.classList.contains('ok') ? '1' : ''; return e.value.trim(); }
function set(id, st, msg){ const li = $(id); li.querySelector('.s').className = 's ' + st;
  li.querySelector('.s').textContent = {ok:'✓',warn:'!',no:'✕',wait:'·'}[st]; li.querySelector('small').textContent = msg; }
function check(){
  const done = REQ.filter(id => val(id)).length;
  $('bar').style.width = Math.round(done / REQ.length * 100) + '%';
  $('cnt').textContent = `${done} / ${REQ.length}`;
  let worst = 'ok';
  const up = st => { const r = {ok:0,wait:1,warn:2,no:3}; if (r[st] > r[worst]) worst = st; };
  const miss = REQ.length - done;
  if (miss){ set('c1','wait',`필수 항목 ${miss}개 남음`); up('wait'); } else set('c1','ok','필수 항목 모두 입력');
  const pos = $('pos').value, level = $('level').value;
  if (level === 'grad'){ set('c2','warn','대학원 과목 → 이번 공모는 학부 우선, 담당자 확인'); up('warn'); }
  else if (pos === 'part'){ set('c2','warn','비전임 교원 → 학과장 추천서 추가 필요'); up('warn'); }
  else set('c2','ok','학부 전공·교양 담당 전임 교원 — 지원 대상');
  const n = +$('sessions').value;
  if (!val('syl')){ set('c3','wait','강의계획서를 올리면 주차 수와 비교합니다'); up('wait'); }
  else if (n > 15){ set('c3','warn',`${n}차시 > 계획서 15주 → 차시 수 확인 필요`); up('warn'); }
  else set('c3','ok',`강의계획서 15주 중 ${n}차시 영상화 · 주차 구성 일치`);
  const when = $('when').value;
  if (when === 'mar'){ set('c4','warn','3월 촬영은 개강 후 탑재 → 1주차 영상 지연 가능'); up('warn'); }
  else set('c4','ok','신청 마감 11.30 이전 · 촬영 일정 확보 가능');
  const plan = $('plan').value.trim();
  if (plan.length < 20){ set('c5','wait','수업 중 활동 계획을 2~3줄 적어 주세요'); up('wait'); }
  else if (!/토론|실습|프로젝트|퀴즈|발표|문제/.test(plan)){ set('c5','warn','영상 이후 강의실 활동(토론·실습 등)을 더 구체적으로'); up('warn'); }
  else set('c5','ok','영상 → 강의실 활동 연결이 분명합니다');
  const v = $('verdict'), btn = $('go');
  const M = {ok:['ok','✓ 접수 가능 — 제출하면 바로 접수됩니다'],warn:['warn','! 제출 가능 · 표시된 항목은 담당 PD 가 확인합니다'],
             wait:['wait','입력을 마치면 AI 가 바로 점검합니다']};
  const [c,t] = M[worst]; v.className = 'verdict ' + c; v.textContent = t;
  btn.disabled = worst === 'wait';
  const shoots = Math.ceil(n / 2);
  $('sum').innerHTML = `<b>${val('name') || '성명 미입력'}</b> · ${val('college') ? $('college').value : '소속 미선택'}<br>${val('course') || '과목 미입력'} · ${n}차시 · ${$('type').querySelector('input:checked').dataset.t}`;
  $('shoots').textContent = `촬영 약 ${shoots}회 (회당 2시간, 2차시씩)`;
}
function submit(){ $('modal').classList.add('on'); }
document.addEventListener('DOMContentLoaded', ()=>{
  document.querySelectorAll('input,select,textarea').forEach(e => e.addEventListener('input', check));
  $('syl').onclick = e => { e.currentTarget.classList.add('ok'); e.currentTarget.innerHTML = '✓ 2027-1_데이터로읽는경영학원론_강의계획서.pdf 업로드됨 (예시)'; check(); };
  $('go').onclick = submit;
  $('close').onclick = () => $('modal').classList.remove('on');
  // 예시 입력 상태로 시작 (화면 시연용)
  $('syl').click();
});
</script>"""


def field(label, inner, cls=""):
    return f'<label class="f {cls}">{label}{inner}</label>'


def apply_page():
    colleges = '<option value="">선택</option>' + "".join(
        f'<option{" selected" if c == "경영대학" else ""}>{c}</option>' for c in COLLEGES)
    descs = ["PPT 위에 설명 · 가장 빠른 제작", "타블릿에 판서하며 설명", "유리칠판에 판서 · 정면 촬영", "전자칠판에 PPT 판서"]
    types = "".join(f'<label><input type="radio" name="type" data-t="{t.split(" ", 1)[1]}"{" checked" if i == 0 else ""}>'
                    f'<span><b>{t}</b><small>{d}</small></span></label>' for i, (t, d) in enumerate(zip(TYPES, descs)))
    sessions = "".join(f'<option{" selected" if n == 12 else ""}>{n}</option>' for n in range(6, 17))
    svc = "".join(f'<label><input type="checkbox"{" checked" if on else ""}>{icon(k, 16)}{t}</label>' for k, t, on in AI_SERVICES)
    plan = ("영상으로 개념을 먼저 보고, 수업 시간에는 실제 기업 데이터를 조별로 분석해 발표합니다. "
            "매주 시작 5분은 영상 내용 확인 퀴즈로 진행합니다.")
    timeline = "".join(f"<li><b>{d}</b><span>{t}</span></li>" for d, t in C["schedule"][2:])
    return head("HY FLIP 제작 신청서", CSS_A + CSS_DK + CSS_HOME + CSS_BOOK + CSS_APPLY) + f"""<body>
{nav(True)}
<section class="band">{img('flipped-class', label='flipped-class')}<div class="w">
  <div class="rec"><i></i>APPLY · 2027-1 제작 교수 모집</div>
  <h1>플립러닝 콘텐츠 제작 신청</h1>
  <p>작성은 5분이면 충분합니다. 제출 전 AI 가 빠진 항목과 지원 조건을 바로 점검하고, 접수되면 담당 PD 가 일주일 안에 연락드립니다.</p>
  <div class="steps3"><span><b>①</b>신청자 정보</span><span><b>②</b>강의 정보</span><span><b>③</b>제작 희망</span><span><b>④</b>AI 점검 → 제출</span></div>
  <div class="demo">프로토타입 · 예시 데이터 · 실제 접수되지 않습니다 · 모집 기간 {C['facts'][0][1]}</div>
</div></section>

<main class="w app">
  <div>
    <div class="card"><h2><span class="n">1</span>신청자 정보</h2>
      <div class="grid2">
        {field('성명 *', '<input id="name" value="김한양" autocomplete="off">')}
        {field('직위', '<select id="pos"><option value="full">전임 교원</option><option value="part">비전임 교원</option></select>')}
        {field('단과대학 *', f'<select id="college">{colleges}</select>')}
        {field('학과 *', '<input id="dept" value="경영학부">')}
        {field('연락처 *', '<input id="phone" value="02-0000-0000" inputmode="tel">')}
        {field('이메일 *', '<input id="email" value="hanyang@example.ac.kr" inputmode="email">')}
      </div>
      <p class="hint">신청에 꼭 필요한 정보만 받습니다. 교내 승인 저장소에만 보관되며, 생성형 AI 에는 개인정보를 넣지 않습니다.</p>
    </div>

    <div class="card"><h2><span class="n">2</span>강의 정보</h2>
      <div class="grid2">
        {field('과목명 *', '<input id="course" value="데이터로 읽는 경영학 원론">')}
        {field('과정', '<select id="level"><option value="ug">학부</option><option value="grad">대학원</option></select>')}
        {field('이수 구분', '<select><option>전공</option><option>교양</option></select>')}
        {field('학점', '<select><option>3학점</option><option>2학점</option><option>1학점</option></select>')}
        {field('개설 학기', '<select><option>2027-1학기</option><option>2027-2학기</option></select>')}
        {field('예상 수강 인원', '<input value="80" inputmode="numeric">')}
      </div>
      <label class="f" style="margin-top:14px">강의계획서 * (PDF · HWP · DOCX)<div class="drop" id="syl">{icon('down', 18)} 파일을 끌어다 놓거나 눌러서 선택</div></label>
    </div>

    <div class="card"><h2><span class="n">3</span>제작 희망</h2>
      <label class="f">콘텐츠 유형</label>
      <div class="types" id="type" style="margin-top:6px">{types}</div>
      <div class="grid2" style="margin-top:14px">
        {field('영상화할 차시 수', f'<select id="sessions">{sessions}</select>')}
        {field('차시당 분량', '<select><option>15분 내외</option><option>25분 내외</option></select>')}
        {field('희망 촬영 시기', '<select id="when"><option value="dec">12월 (방학 전)</option><option value="jan">1월</option><option value="feb">2월</option><option value="mar">3월 (개강 후)</option></select>')}
        {field('희망 스튜디오', '<select><option>상관없음 (PD 추천)</option><option>강의 촬영 스튜디오</option><option>크로마키 스튜디오</option><option>라이트보드</option></select>')}
      </div>
      <label class="f" style="margin-top:14px">AI 후반작업 (복수 선택)</label>
      <div class="svc" style="margin-top:6px">{svc}</div>
      <label class="f" style="margin-top:14px">수업 중 활동 계획 * — 영상을 본 뒤 강의실에서 무엇을 하나요?<textarea id="plan" rows="3">{plan}</textarea></label>
    </div>

    <div class="card"><h2><span class="n">4</span>확인과 동의</h2>
      <label class="agree"><input type="checkbox" id="agree1" checked><span>개인정보 수집·이용 동의 (필수)<small>성명·소속·연락처·이메일 · 사업 종료 후 1년 보관 (예시)</small></span></label>
      <label class="agree"><input type="checkbox" checked><span>저작권 협약 안내 확인<small>완성 영상은 협약에 따라 교수님과 대학이 함께 보유합니다</small></span></label>
      <label class="agree"><input type="checkbox"><span>제작 사례 공개 동의 (선택)<small>홈페이지 '먼저 시작한 교수님들'에 소개될 수 있습니다</small></span></label>
    </div>
  </div>

  <aside class="side">
    <div class="card aibox"><h2><span class="n">AI</span>제출 전 사전 점검</h2>
      <div class="summary" id="sum"></div>
      <div style="display:flex;justify-content:space-between;font-size:12px;color:#9fb0c8"><span>입력 진행</span><span id="cnt"></span></div>
      <div class="prog"><i id="bar"></i></div>
      <ul class="chk">
        <li id="c1"><span class="s wait">·</span><div>필수 항목<small></small></div></li>
        <li id="c2"><span class="s wait">·</span><div>지원 대상<small></small></div></li>
        <li id="c3"><span class="s wait">·</span><div>강의계획서 · 차시 수<small></small></div></li>
        <li id="c4"><span class="s wait">·</span><div>제작 일정<small></small></div></li>
        <li id="c5"><span class="s wait">·</span><div>플립러닝 설계 (AI 점검)<small></small></div></li>
      </ul>
      <div style="font-size:12px;color:#9fb0c8;margin-bottom:4px">예상 진행 일정 · <span id="shoots"></span></div>
      <ul class="plan">{timeline}</ul>
      <div class="verdict wait" id="verdict"></div>
      <button class="btn gold" id="go" disabled>신청서 제출</button>
      <p class="note2" style="color:#9fb0c8">제출하면 접수 메일이 바로 가고, 신청 내용은 사업단 시트에 자동 기록됩니다. 수기 입력은 없습니다.</p>
    </div>
  </aside>
</main>

<div class="modal" id="modal"><div class="box2">
  <h3>신청서가 접수되었습니다</h3>
  <div class="rcpt">접수 번호 HYF-2027-0142 (예시)</div>
  <p style="color:var(--muted)">입력하신 이메일로 접수 확인 메일을 보냈어요. 아래 순서로 진행됩니다.</p>
  <ul class="tl">
    <li>사업단 시트 자동 기록<small>중복 신청 · 누락 항목 자동 검사</small></li>
    <li>AI 신청 요약 → 담당 PD 배정<small>과목 · 유형 · 활동 계획을 한 장으로 정리해 PD 에게 전달</small></li>
    <li>담당 PD 연락 (7일 이내)<small>궁금한 점 확인 · 기획 컨설팅 일정 제안</small></li>
    <li>12.10 선정 결과 발표<small>메일 · 문자로 안내</small></li>
    <li>선정 후 스튜디오 예약 열림<small>셀프 스튜디오 예약 화면에서 촬영 일정 선택</small></li>
  </ul>
  <button class="btn primary" id="close">확인</button>
</div></div>
{footer()}
{IMG_JS}
{APPLY_JS}
</body></html>
"""


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "apply.html").write_text(apply_page(), encoding="utf-8")
    print("apply/apply.html")


if __name__ == "__main__":
    main()
