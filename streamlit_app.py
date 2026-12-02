import os

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="하스스톤 직업 성향 테스트",
    page_icon="🧪",
    layout="centered",
)

# 선술집 테마: 어두운 목재, 따뜻한 촛불 빛, 황동 테두리
TAVERN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@500;700&display=swap');

html, body, [class*="css"] { font-family: 'Noto Serif KR', Georgia, serif; }

/* 배경: 따뜻한 촛불 빛 + 나무 결 + 어두운 원목 */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse at 50% -10%, rgba(255,170,70,0.30) 0%, rgba(255,130,40,0.08) 45%, transparent 75%),
    repeating-linear-gradient(90deg, rgba(0,0,0,0.14) 0px, rgba(0,0,0,0.14) 2px, transparent 2px, transparent 96px),
    repeating-linear-gradient(0deg, rgba(255,220,160,0.03) 0px, rgba(255,220,160,0.03) 1px, transparent 1px, transparent 6px),
    linear-gradient(180deg, #3d2615 0%, #24140a 100%);
}
[data-testid="stHeader"] { background: transparent; }

/* 사이드바: 어두운 목재 판넬 */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #2e1b0e 0%, #1c0f07 100%);
  border-right: 2px solid #8a5a2b;
}

/* 제목과 본문 글자: 양피지 톤 */
h1, h2, h3 { color: #f4d9a6 !important; text-shadow: 0 2px 4px rgba(0,0,0,0.7); }
p, label, li, .stMarkdown, .stCaption, [data-testid="stCaptionContainer"] { color: #f1e2c6; }

/* 카드: 나무 판자 질감 */
[data-testid="stVerticalBlockBorderWrapper"] > div {
  background:
    repeating-linear-gradient(0deg, rgba(0,0,0,0.10) 0px, rgba(0,0,0,0.10) 1px, transparent 1px, transparent 28px),
    linear-gradient(180deg, #4d3019 0%, #35200f 100%);
  border: 2px solid #b07a3a !important;
  border-radius: 6px;
  box-shadow: inset 0 0 28px rgba(0,0,0,0.55), 0 6px 14px rgba(0,0,0,0.55);
}

/* 버튼: 황동 테두리 + 촛불 광택 */
button[kind="secondary"], button[kind="primary"] {
  background: linear-gradient(180deg, #8a5524 0%, #4e2e12 100%) !important;
  border: 2px solid #d9a441 !important;
  color: #ffe2a8 !important;
  font-weight: 700;
  box-shadow: 0 0 10px rgba(255,170,60,0.30);
}
button[kind="secondary"]:hover, button[kind="primary"]:hover {
  box-shadow: 0 0 16px rgba(255,190,90,0.65) !important;
  color: #fff3d0 !important;
}

/* 진행 막대: 촛불색 */
[data-testid="stProgress"] > div > div > div > div {
  background: linear-gradient(90deg, #ffb347 0%, #ff8c1a 100%) !important;
}

/* 입력창: 어두운 나무 */
input, textarea {
  background: #2a1a0c !important;
  color: #f6e3bd !important;
  border: 1px solid #8a5a2b !important;
}

/* 라디오 선택지 */
[data-testid="stRadio"] label p { color: #f6e3bd !important; font-size: 1.02rem; }

/* ---- 모션 ---- */

/* 촛불 빛이 흔들리는 효과 (클릭을 막지 않도록 투명 오버레이) */
[data-testid="stAppViewContainer"]::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  background: radial-gradient(ellipse at 50% -5%, rgba(255,160,60,0.22) 0%, transparent 60%);
  mix-blend-mode: screen;
  animation: candle-flicker 3.2s ease-in-out infinite;
  z-index: 0;
}
@keyframes candle-flicker {
  0%, 100% { opacity: 0.85; }
  20% { opacity: 1; }
  45% { opacity: 0.7; }
  70% { opacity: 0.95; }
}

/* 카드와 질문이 아래에서 부드럽게 올라오기 */
@keyframes rise-in {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stSubheader"] {
  animation: rise-in 0.55s ease-out both;
}

/* 버튼: 마우스를 올리면 살짝 떠오르기 */
button[kind="secondary"], button[kind="primary"] {
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}
button[kind="secondary"]:hover, button[kind="primary"]:hover {
  transform: translateY(-2px);
}
button[kind="secondary"]:active, button[kind="primary"]:active {
  transform: translateY(0);
}

/* 진행 막대가 부드럽게 채워지기 */
[data-testid="stProgress"] > div > div > div > div {
  transition: width 0.5s ease;
}

/* 움직임 줄이기 설정을 켠 사용자는 모션 없이 보기 */
@media (prefers-reduced-motion: reduce) {
  [data-testid="stAppViewContainer"]::before,
  [data-testid="stVerticalBlockBorderWrapper"],
  [data-testid="stSubheader"] {
    animation: none !important;
  }
  button[kind="secondary"], button[kind="primary"] {
    transition: none !important;
  }
}
</style>
"""
st.markdown(TAVERN_CSS, unsafe_allow_html=True)

# 마우스 포인터를 따라 밝아지는 촛불 빛 (움직임 줄이기 설정이면 건너뜀)
CURSOR_GLOW_JS = """
<script>
(function () {
  try {
    const doc = window.parent.document;
    const reduce = window.parent.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || doc.getElementById("cursor-glow")) return;

    // 빛 덩어리가 원형이 아니라 모양이 계속 바뀌도록 키프레임을 추가
    const style = doc.createElement("style");
    style.textContent =
      "@keyframes blob-a{" +
      "0%{transform:translate(0,0) rotate(0deg) scale(1,1);border-radius:30% 70% 70% 30%/30% 30% 70% 70%}" +
      "35%{transform:translate(22px,-14px) rotate(110deg) scale(1.35,0.7);border-radius:70% 30% 30% 70%/60% 40% 60% 40%}" +
      "70%{transform:translate(-18px,12px) rotate(220deg) scale(0.8,1.3);border-radius:40% 60% 45% 55%/70% 30% 70% 30%}" +
      "100%{transform:translate(0,0) rotate(360deg) scale(1,1);border-radius:30% 70% 70% 30%/30% 30% 70% 70%}}" +
      "@keyframes blob-b{" +
      "0%{transform:translate(0,0) rotate(0deg) scale(1.1,0.8);border-radius:60% 40% 30% 70%/60% 30% 70% 40%}" +
      "40%{transform:translate(-24px,16px) rotate(-120deg) scale(0.75,1.35);border-radius:40% 60% 70% 30%/40% 60% 40% 60%}" +
      "100%{transform:translate(12px,-10px) rotate(-240deg) scale(1.3,0.85);border-radius:60% 40% 30% 70%/60% 30% 70% 40%}}";
    doc.head.appendChild(style);

    const glow = doc.createElement("div");
    glow.id = "cursor-glow";
    glow.style.cssText =
      "position:fixed;inset:0;pointer-events:none;z-index:1;opacity:0;" +
      "mix-blend-mode:screen;transition:opacity 0.4s ease;";

    // 덩어리 하나: 바깥 래퍼가 포인터를 따라가고, 안쪽 덩어리가 제자리에서 일렁인다
    const makeBlob = (anim, dur, color, lag) => {
      const wrap = doc.createElement("div");
      wrap.style.cssText =
        "position:absolute;left:0;top:0;width:0;height:0;" +
        "transition:left " + lag + "s ease-out,top " + lag + "s ease-out;";
      const blob = doc.createElement("div");
      blob.style.cssText =
        "position:absolute;left:-220px;top:-170px;width:440px;height:340px;" +
        "background:radial-gradient(closest-side," + color + ",transparent 85%);" +
        "filter:blur(10px);animation:" + anim + " " + dur + "s ease-in-out infinite alternate;";
      wrap.appendChild(blob);
      glow.appendChild(wrap);
      return wrap;
    };
    const wrapA = makeBlob("blob-a", 3.4, "rgba(255,200,110,0.30)", 0.18);
    const wrapB = makeBlob("blob-b", 4.6, "rgba(255,160,70,0.20)", 0.35);
    doc.body.appendChild(glow);

    doc.addEventListener("mousemove", function (e) {
      [wrapA, wrapB].forEach(function (w) {
        w.style.left = e.clientX + "px";
        w.style.top = e.clientY + "px";
      });
      glow.style.opacity = "1";
    });
    doc.documentElement.addEventListener("mouseleave", function () {
      glow.style.opacity = "0";
    });
  } catch (err) {
    // 부모 페이지 접근이 막힌 환경에서는 효과만 건너뜀
  }
})();
</script>
"""
components.html(CURSOR_GLOW_JS, height=0)

# 이미지 경로 (앱 파일 기준 assets 폴더)
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")

MODEL_OPTIONS = [
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
]

# 2. 직업별 짧은 설명 (카드 정보 없이 성향 위주로 작성)
CLASS_INFO = {
    "전사": "정면 돌파를 좋아하고, 강한 힘과 버티는 힘으로 밀어붙이는 성향입니다.",
    "성기사": "정의감이 강하고, 동료를 지키며 균형 있게 싸우는 성향입니다.",
    "사냥꾼": "자연과 추적을 좋아하고, 멀리서 정확하게 노리는 성향입니다.",
    "도적": "기습과 계산을 즐기고, 작은 틈을 놓치지 않는 성향입니다.",
    "마법사": "연구와 지식을 좋아하고, 화려한 주문으로 판을 바꾸는 성향입니다.",
    "사제": "배려심이 많고, 치유와 보호로 동료를 살리는 성향입니다.",
    "흑마법사": "욕망을 다루고, 대가를 치르더라도 강한 힘을 얻으려는 성향입니다.",
    "드루이드": "자연과 함께하고, 상황에 따라 모습을 바꾸는 유연한 성향입니다.",
    "주술사": "원소의 힘을 다루고, 즉흥적으로 균형을 맞추는 성향입니다.",
    "죽음의 기사": "집념이 강하고, 죽음과 부활의 힘을 다루는 성향입니다.",
    "악마사냥꾼": "분노와 자유를 좋아하고, 빠르고 날렵하게 공격하는 성향입니다.",
}

# 3. 데 아키타입(덱 성향) 설명
ARCHETYPE_INFO = {
    "어그로": "빠르게 몰아쳐서 상대가 준비할 틈을 주지 않는 스타일입니다.",
    "컨트롤": "상대의 위협을 하나씩 지우고, 마지막에 우위를 잡는 스타일입니다.",
    "미드레인지": "하수인을 적절히 교환하며 중반에 유리한 판을 만드는 균형형 스타일입니다.",
    "콤보": "특정 카드 조합을 맞춰서 한 번에 터뜨리는 스타일입니다.",
    "소환형": "하수인과 소환물을 계속 쌓아서 물량으로 밀어붙이는 스타일입니다.",
    "드로우형": "필요한 카드를 계속 뽑아서 선택지를 넓히는 스타일입니다.",
}

# 4. 질문 10개 (선택지마다 어울리는 직업 목록과 아키타입 목록)
QUESTIONS = [
    {
        "q": "주말에 주로 어떻게 시간을 보내나요?",
        "options": [
            ("친구들과 몸을 쓰는 활동을 한다 (운동, 등산 등)", ["전사", "악마사냥꾼"], ["어그로"]),
            ("혼자 조용히 취미를 즐긴다 (그림, 독서 등)", ["마법사", "사냥꾼"], ["컨트롤"]),
            ("자연 속에서 산책하거나 캠핑을 간다", ["드루이드", "사냥꾼"], ["미드레인지"]),
            ("사람들을 챙기며 모임이나 봉사에 참여한다", ["사제", "성기사"], ["미드레인지"]),
        ],
    },
    {
        "q": "친구가 곤란해하고 있다면 나는?",
        "options": [
            ("앞에 나서서 바로 해결해 준다", ["성기사", "전사"], ["어그로"]),
            ("말없이 조용히 옆에서 도와준다", ["도적", "사제"], ["콤보"]),
            ("머리를 굴려 방법을 찾아 준다", ["마법사", "흑마법사"], ["콤보"]),
            ("분위기를 보고 같이 뭘 할지 정한다", ["드루이드", "주술사"], ["소환형"]),
        ],
    },
    {
        "q": "일을 할 때 선호하는 방식은?",
        "options": [
            ("빠르게 여러 가지를 동시에 처리한다", ["악마사냥꾼", "전사"], ["어그로"]),
            ("차근차근 계획을 세워서 진행한다", ["마법사", "사제"], ["컨트롤"]),
            ("중요한 것만 골라서 정확하게 한다", ["사냥꾼", "도적"], ["드로우형"]),
            ("그때그때 흐름을 보고 유연하게 바꾼다", ["드루이드", "주술사"], ["미드레인지"]),
        ],
    },
    {
        "q": "사람들과 어울릴 때 나는?",
        "options": [
            ("분위기를 이끄는 편이다", ["성기사", "전사"], ["미드레인지"]),
            ("상대방을 잘 챙기는 편이다", ["사제", "드루이드"], ["소환형"]),
            ("혼자 있는 시간도 중요하게 생각한다", ["도적", "악마사냥꾼"], ["어그로"]),
            ("가까운 사람과 깊게 어울리는 편이다", ["죽음의 기사", "흑마법사"], ["콤보"]),
        ],
    },
    {
        "q": "나를 움직이는 가장 큰 힘은 무엇인가요?",
        "options": [
            ("나의 신념과 가치", ["성기사", "사제"], ["미드레인지"]),
            ("자연과 계절의 흐름", ["드루이드", "주술사"], ["소환형"]),
            ("끝까지 해내겠다는 집념", ["죽음의 기사", "흑마법사"], ["컨트롤"]),
            ("새로운 지식을 알아가는 즐거움", ["마법사", "사냥꾼"], ["드로우형"]),
        ],
    },
    {
        "q": "일이 잘 풀렸을 때 가장 뿌듯한 순간은?",
        "options": [
            ("모두를 압도하는 결과를 냈을 때", ["전사", "악마사냥꾼"], ["어그로"]),
            ("아무도 모르게 준비한 일이 통했을 때", ["도적", "마법사"], ["콤보"]),
            ("누군가를 살리거나 도움이 됐을 때", ["사제", "드루이드"], ["미드레인지"]),
            ("어려움을 버텨 끝까지 이겼을 때", ["죽음의 기사", "성기사"], ["컨트롤"]),
        ],
    },
    {
        "q": "여행 갈 때 짐을 싸는 스타일은?",
        "options": [
            ("필요한 것만 최소로 챙긴다", ["도적", "악마사냥꾼"], ["어그로"]),
            ("체크리스트를 보고 꼼꼼히 챙긴다", ["마법사", "사제"], ["컨트롤"]),
            ("가방을 가득 채워서 간다", ["사냥꾼", "드루이드"], ["소환형"]),
            ("가서 필요한 걸 그때그때 구한다", ["주술사", "사냥꾼"], ["드로우형"]),
        ],
    },
    {
        "q": "새로운 게임을 배울 때 나는?",
        "options": [
            ("바로 부딪혀 보면서 익힌다", ["전사", "악마사냥꾼"], ["어그로"]),
            ("설명서부터 꼼꼼히 읽는다", ["마법사", "흑마법사"], ["콤보"]),
            ("공략 영상을 보고 따라 해 본다", ["사냥꾼", "성기사"], ["미드레인지"]),
            ("나만의 방식을 찾아 실험한다", ["드루이드", "주술사"], ["소환형"]),
        ],
    },
    {
        "q": "상대가 강한 적을 내놓으면 나는?",
        "options": [
            ("바로 맞받아쳐서 밀어낸다", ["악마사냥꾼", "전사"], ["어그로"]),
            ("확실히 막을 방법을 기다린다", ["사제", "마법사"], ["컨트롤"]),
            ("여러 명으로 한꺼번에 밀어붙인다", ["주술사", "드루이드"], ["소환형"]),
            ("조합이 맞을 때 한 번에 끝낸다", ["도적", "흑마법사"], ["콤보"]),
        ],
    },
    {
        "q": "게임이 끝나고 어떤 순간이 가장 좋나요?",
        "options": [
            ("짧고 굵게 이겼을 때", ["악마사냥꾼", "도적"], ["어그로"]),
            ("예상대로 계획이 딱 맞았을 때", ["마법사", "사제"], ["컨트롤"]),
            ("여러 판을 거치며 꾸준히 올라갈 때", ["성기사", "드루이드"], ["미드레인지"]),
            ("새로운 조합을 발견했을 때", ["흑마법사", "죽음의 기사"], ["콤보"]),
        ],
    },
]

SYSTEM_PROMPT = """
[언어 규칙]
- 반드시 한국어로만 답변해. 영어 문장으로 답하지 마.
- 존댓말(해요체)로 답해. 반말은 절대 쓰지 마.

너는 하스스톤 직업 추천 상담가야. 사용자의 성향 테스트 결과(직업과 덱 아키타입)를 받으면,
1. 1위 직업과 1위 아키타입이 어떤 성향인지 친근하게 설명하고
2. 두 가지가 잘 맞는 이유를 두세 문장으로 말하고
3. 처음 시작하는 사람을 위한 플레이 팁을 두세 가지 알려 줘.

[주의 사항]
- 카드 이름, 마나 코스트, 공격력, 체력 같은 구체적인 카드 수치는 말하지 마. 정확한 정보를 확인할 수 없기 때문이야.
- 직업과 플레이 스타일 위주로만 설명해.
- 결과가 맞지 않는다고 느낄 수도 있으니, 2위 직업도 짧게 언급하고 선택은 사용자에게 맡겨.
"""

TOTAL = len(QUESTIONS)


def ask_groq(api_key: str, model: str, user_content: str) -> str:
    """Groq API를 호출해 성향 결과 설명을 받아온다."""
    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.4,
        max_tokens=1024,
    )
    return completion.choices[0].message.content.strip()


def compute_result(selected_indexes: list[int]):
    """선택한 답변으로 직업 순위와 아키타입 순위를 계산한다."""
    class_scores = {name: 0 for name in CLASS_INFO}
    archetype_scores = {name: 0 for name in ARCHETYPE_INFO}
    for q_idx, opt_idx in enumerate(selected_indexes):
        _, classes, archetypes = QUESTIONS[q_idx]["options"][opt_idx]
        for name in classes:
            class_scores[name] += 1
        for name in archetypes:
            archetype_scores[name] += 1

    class_order = list(CLASS_INFO.keys())
    archetype_order = list(ARCHETYPE_INFO.keys())
    class_ranking = sorted(class_scores.items(), key=lambda x: (-x[1], class_order.index(x[0])))
    archetype_ranking = sorted(archetype_scores.items(), key=lambda x: (-x[1], archetype_order.index(x[0])))
    return class_ranking, archetype_ranking


def reset_test() -> None:
    """테스트를 처음 상태로 되돌린다."""
    st.session_state.started = False
    st.session_state.step = 0
    st.session_state.answers = [None] * TOTAL
    st.session_state.pop("result", None)
    st.session_state.pop("ai_explanation", None)
    for i in range(TOTAL):
        st.session_state.pop(f"ans_{i}", None)


# 5. 세션 상태 초기화
if (
    "step" not in st.session_state
    or len(st.session_state.get("answers", [])) != TOTAL
    or not 0 <= st.session_state.step <= TOTAL
):
    reset_test()

# 6. 사이드바: API 키와 모델 (AI 설명을 받을 때만 필요)
with st.sidebar:
    st.header("🔑 AI 설명 설정")
    st.caption("API 키가 없어도 테스트 결과는 볼 수 있습니다. AI 설명을 받으려면 키를 입력하세요.")
    groq_api_key = st.text_input("Groq API Key", type="password")
    selected_model = st.selectbox("사용할 AI 모델", MODEL_OPTIONS, index=0)

# 7. 상단 제목
if os.path.exists(LOGO_PATH):
    logo_col, title_col = st.columns([1, 8], vertical_alignment="center")
    with logo_col:
        st.image(LOGO_PATH, width=64)
    with title_col:
        st.title("하스스톤 직업 성향 테스트")
else:
    st.title("🧪 하스스톤 직업 성향 테스트")

# 시작 화면: 버튼을 눌러야 질문이 시작된다
if not st.session_state.get("started", False):
    with st.container(border=True):
        st.subheader("선술집에 들어온 모험가님, 환영합니다")
        st.write(
            "열 가지 질문에 답하면 나와 잘 맞는 하스스톤 직업과 덱 스타일을 찾아 드립니다. "
            "정답은 없으니 떠오르는 대로 골라 주세요."
        )
    if st.button("🍺 시작하기", type="primary", use_container_width=True):
        st.session_state.started = True
        st.rerun()
    st.stop()

step = st.session_state.step

# 8. 질문 페이지 (한 페이지에 질문 하나)
if step < TOTAL:
    question = QUESTIONS[step]
    labels = [option[0] for option in question["options"]]

    st.progress(step / TOTAL, text=f"{step + 1} / {TOTAL}")
    st.subheader(question["q"])

    saved = st.session_state.answers[step]
    st.radio(
        "답을 골라 주세요",
        labels,
        index=labels.index(saved) if saved is not None else None,
        key=f"ans_{step}",
        label_visibility="collapsed",
    )

    col_prev, col_next = st.columns(2)
    with col_prev:
        if step > 0 and st.button("← 이전", use_container_width=True):
            st.session_state.step = step - 1
            st.rerun()
    with col_next:
        is_last = step == TOTAL - 1
        button_label = "결과 보기 →" if is_last else "다음 →"
        if st.button(button_label, type="primary", use_container_width=True):
            chosen = st.session_state.get(f"ans_{step}")
            if chosen is None:
                st.warning("답을 먼저 골라 주세요.")
            else:
                st.session_state.answers[step] = labels.index(chosen)
                if is_last:
                    st.session_state.result = compute_result(st.session_state.answers)
                    st.session_state.pop("ai_explanation", None)
                    st.session_state.step = TOTAL
                else:
                    st.session_state.step = step + 1
                st.rerun()

# 9. 결과 페이지
else:
    class_ranking, archetype_ranking = st.session_state["result"]
    top_class, _ = class_ranking[0]
    top_archetype, _ = archetype_ranking[0]

    st.progress(1.0, text="테스트 완료")
    with st.container(border=True):
        st.subheader(f"🏆 추천 직업: {top_class}")
        st.write(CLASS_INFO[top_class])
        st.markdown("**다른 직업 순위**")
        for rank, (name, _) in enumerate(class_ranking[1:3], start=2):
            st.write(f"{rank}위. {name}  ({CLASS_INFO[name]})")

    with st.container(border=True):
        st.subheader(f"🃏 추천 데 아키타입: {top_archetype}")
        st.write(ARCHETYPE_INFO[top_archetype])
        st.markdown("**다른 아키타입 순위**")
        for rank, (name, _) in enumerate(archetype_ranking[1:3], start=2):
            st.write(f"{rank}위. {name}  ({ARCHETYPE_INFO[name]})")

    if groq_api_key:
        if st.button("🤖 AI에게 자세히 설명 받기", use_container_width=True):
            user_content = (
                f"[성향 테스트 결과]\n"
                f"직업 1위: {class_ranking[0][0]}, 2위: {class_ranking[1][0]}\n"
                f"아키타입 1위: {archetype_ranking[0][0]}, 2위: {archetype_ranking[1][0]}\n"
                "이 결과를 바탕으로 설명해 줘."
            )
            with st.spinner("AI가 결과를 정리하는 중..."):
                try:
                    st.session_state["ai_explanation"] = ask_groq(
                        groq_api_key, selected_model, user_content
                    )
                except Exception as e:
                    st.error(f"에러가 발생했습니다: {e}")

        if "ai_explanation" in st.session_state:
            with st.container(border=True):
                st.subheader("AI 설명")
                st.markdown(st.session_state["ai_explanation"])
    else:
        st.info("사이드바에 Groq API Key를 입력하면 AI가 결과를 더 자세히 설명해 드립니다.")

    if st.button("🔄 다시 테스트하기", use_container_width=True):
        reset_test()
        st.rerun()
