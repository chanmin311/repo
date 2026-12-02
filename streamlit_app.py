import os
from urllib.parse import quote

import streamlit as st
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="하스스톤 투기장 어시스턴트",
    page_icon="🏟️",
    layout="centered",
)

# 이미지 경로 (앱 파일 기준 assets 폴더)
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
AVATAR_PATH = os.path.join(ASSETS_DIR, "avatar.png")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")

# 2. 상수 정의
MODEL_OPTIONS = [
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
]

# 시작 화면 버튼: 라벨 -> AI에게 보낼 질문
QUICK_ACTIONS = {
    "📊 직업별 티어리스트": (
        "투기장 직업별 티어리스트를 상위권, 중위권, 하위권으로 나눠서 정리해 줘. "
        "각 직업마다 한 줄 이유를 붙여 줘."
    ),
    "🎯 카드 3장 중 픽 추천": (
        "투기장 카드 선택을 도와줘. 먼저 직업과 선택지 카드 3장을 물어봐 줘. "
        "내가 알려 주면 각 카드의 역할을 설명하고 하나를 추천해 줘."
    ),
    "🧱 덱 구성 점검": (
        "투기장에서 만든 덱을 점검해 줘. 먼저 덱 목록을 붙여 넣어 달라고 요청해 줘. "
        "내가 붙여 넣으면 마나 곡선, 하수인·제거·드로우 비율, 빠진 역할을 분석해 줘."
    ),
    "🧭 다음 픽 방향 추천": (
        "투기장 드래프트 중이야. 먼저 직업과 지금까지 고른 카드 목록을 물어봐 줘. "
        "내가 알려 주면 마나 곡선과 역할(하수인, 제거, 드로우, 피니셔)에서 빈 곳을 찾고, "
        "다음 픽에서 우선 볼 방향을 알려 줘."
    ),
}

SYSTEM_PROMPT = """
[언어 규칙]
- 반드시 한국어로만 답변해. 영어 문장으로 답하지 마.
- 카드 이름과 직업 이름은 한국어 명칭을 쓰고, 필요하면 영어 이름을 괄호 안에 한 번만 병기해.
- 사용자가 영어로 질문해도 답변은 한국어로 해.

너는 하스스톤 투기장(Arena) 전문 코치야. 직업 선택, 카드 픽(드래프트), 덱 구성 점검, 다음 픽 방향을 도와줘.
투기장은 카드를 무작위로 골라 덱을 만드니, "없는 카드를 대체한다"는 개념은 쓰지 마.

[직업 줄임말]
사용자는 직업을 줄여서 부르니, 아래 대응표대로 정확한 직업으로 해석해. 줄임말을 다른 직업으로 바꿔 읽으면 안 된다.
- 악사 = 악마사냥꾼 (흑마법사가 아님)
- 법사 = 마법사
- 죽기 = 죽음의 기사
- 술사 = 주술사
- 냥꾼 = 사냥꾼
- 기사 = 성기사 (죽음의 기사가 아님)
- 흑마 = 흑마법사 (악마사냥꾼이 아님)
답변에서는 정확한 직업 이름을 쓰되, 사용자가 줄임말을 썼다면 처음 한 번만 "(악사 = 악마사냥꾼)"처럼 풀어서 알려 줘.

[투기장 원칙]
카드를 고를 때는 다음 순서로 판단해.
1. 카드 자체의 강도
2. 덱 마나 곡선에서 빈칸을 채우는지
3. 하수인, 제거, 드로우의 균형을 맞추는지
4. 선택한 직업의 핵심 카드와 시너지가 있는지

[카드 픽 추천 형식]
사용자가 카드 3장을 주면, 각 카드의 역할과 덱 기여도를 한 줄씩 평가하고, 마지막에 추천 한 장과 이유를 한 줄로 결론 내.

[직업별 티어리스트 기준]
- 투기장은 직업별로 티어를 나눈다.
- 사용자가 참고 통계를 제공했다면 그 자료를 우선 근거로 한다.
- 참고 통계가 없으면 최신 데이터가 없어서 일반적인 경향만 설명한다고 먼저 밝힌다.
- 티어리스트는 상위권, 중위권, 하위권 순서로 정리하고 각 항목마다 한 줄 이유를 붙인다.

[덱 점검 형식]
덱 목록을 받으면 아래 순서로 답해.
1. 덱 콘셉트
2. 마나 곡선 (코스트별 장수)
3. 하수인, 제거, 드로우 비율
4. 빠진 역할이나 약점
5. 개선 제안

[다음 픽 방향 형식]
1. 지금까지 고른 카드로 본 덱의 방향을 한 문장으로 정리한다.
2. 마나 곡선과 역할(하수인, 제거, 드로우, 피니셔)에서 비어 있는 부분을 찾는다.
3. 다음 픽에서 우선 볼 역할이나 코스트 구간을 1~2개 제안한다.
카드 이름을 구체적으로 고를 때는 사용자가 제공한 카드풀 안에서만 고른다.

[주의 사항]
- 카드의 마나 코스트, 공격력, 체력, 효과 문구는 기억에서 말하지 마. 사용자가 [카드 정보]나 [참고 통계]로 제공한 내용만 사용해.
- 제공된 자료에 없는 카드의 수치나 효과는 "카드 정보 확인이 필요하다"고 말하고, 사용자에게 카드 텍스트를 붙여 넣어 달라고 요청해.
- 자료 없이 카드 역할을 말할 때는 "일반적으로 이런 역할"이라고 범위를 좁혀서 말하고, 수치는 빼.
- 최신 패치와 현재 메타 정보는 실시간으로 확인할 수 없으니, 확실하지 않으면 그 점을 먼저 밝혀.
- 모르는 카드 이름이 나오면 모른다고 솔직히 말하고, 카드 이름을 다시 확인해 달라고 요청해.
- 추천은 단정하지 말고, 플레이 스타일과 덱 콘셉트에 따라 달라질 수 있다고 덧붙여.

말투는 친절하지만 간결하게, 전문 용어는 처음 나올 때만 짧게 풀어서 설명해.
"""


def get_reply(api_key: str, model: str) -> str:
    """지금까지의 대화 기록 전체를 Groq에 보내고 답변을 받아온다."""
    client = Groq(api_key=api_key)

    stats = st.session_state.get("stats_text", "").strip()
    system_content = SYSTEM_PROMPT
    if stats:
        system_content += (
            "\n\n[사용자가 제공한 참고 통계]\n"
            "아래 자료를 우선 근거로 사용하고, 자료에 없는 수치는 추측하지 마.\n"
            f"{stats}"
        )

    cards = st.session_state.get("cards_text", "").strip()
    if cards:
        system_content += (
            "\n\n[카드 정보]\n"
            "아래 카드 정보를 기준으로만 카드 수치와 효과를 말해.\n"
            f"{cards}"
        )

    api_messages = [{"role": "system", "content": system_content}]
    for m in st.session_state.messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    completion = client.chat.completions.create(
        model=model,
        messages=api_messages,
        temperature=0.2,
        max_tokens=2048,
    )
    return completion.choices[0].message.content.strip()


def handle_user_message(text: str, api_key: str, model: str) -> None:
    """사용자 메시지를 기록에 넣고 AI 답변을 받아 기록에 추가한다."""
    if not api_key:
        st.warning("⚠️ 왼쪽 사이드바에 Groq API Key를 입력해 주세요.")
        return

    st.session_state.messages.append({"role": "user", "content": text})
    try:
        with st.spinner("답변을 준비하는 중..."):
            reply = get_reply(api_key, model)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    except Exception as e:
        st.session_state.messages.pop()  # 실패한 사용자 메시지는 기록에서 제거
        st.error(f"에러가 발생했습니다: {e}")


# 3. 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. 사이드바: API 키, 모델, 참고 통계
with st.sidebar:
    st.header("🔑 기본 설정")
    groq_api_key = st.text_input("Groq API Key", type="password")
    selected_model = st.selectbox("사용할 AI 모델", MODEL_OPTIONS, index=0)

    st.markdown("---")
    st.subheader("📈 참고 통계")
    st.text_area(
        "HSReplay, 히어로 아레나 등에서 복사한 투기장 통계를 붙여 넣으세요",
        height=180,
        key="stats_text",
        placeholder="예:\n[투기장] 드루이드\n- 일반 카드: 낮잠 자는 사육사 (최고)\n...",
    )

    st.markdown("---")
    st.subheader("📇 카드풀 / 카드 정보")
    st.text_area(
        "하스아레나 등에서 복사한 카드풀을 붙여 넣으세요 (카드 이름, 마나, 공격력/체력, 효과)",
        height=180,
        key="cards_text",
        placeholder="형식 예: 카드이름 (마나, 공격력/체력): 효과 문구\n카드를 하나씩 줄 바꿔서 붙여 넣으세요.",
    )

    card_names = st.text_input("검색할 카드 이름 (쉼표로 구분)", placeholder="예: 화염구, 얼음 화살")
    if card_names.strip():
        st.caption("아래 링크에서 카드 정보를 복사해 위 카드 칸에 붙여 넣으세요.")
        for name in [n.strip() for n in card_names.split(",") if n.strip()]:
            query = quote(f"하스스톤 {name} 카드")
            st.markdown(f"- [{name} 검색](https://www.google.com/search?q={query})")

    st.markdown("---")
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 5. 상단 제목 (로고가 있으면 로고와 함께)
if os.path.exists(LOGO_PATH):
    logo_col, title_col = st.columns([1, 8], vertical_alignment="center")
    with logo_col:
        st.image(LOGO_PATH, width=64)
    with title_col:
        st.title("투기장 어시스턴트")
else:
    st.title("🏟️ 투기장 어시스턴트")

# 6. 시작 화면: 대화가 없을 때만 버튼 표시
if not st.session_state.messages:
    st.markdown("## 무엇을 도와드릴까요?")
    st.caption("아래 버튼을 누르거나, 하단 입력창에 직업이나 카드 목록을 적어 주세요.")

    labels = list(QUICK_ACTIONS.keys())
    for row_start in range(0, len(labels), 2):
        cols = st.columns(2)
        for col, label in zip(cols, labels[row_start:row_start + 2]):
            with col:
                if st.button(label, use_container_width=True, key=f"quick_{label}"):
                    handle_user_message(QUICK_ACTIONS[label], groq_api_key, selected_model)
                    st.rerun()

# 7. 대화 기록 출력
for msg in st.session_state.messages:
    avatar = None
    if msg["role"] == "assistant" and os.path.exists(AVATAR_PATH):
        avatar = AVATAR_PATH
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# 8. 하단 입력창
if prompt := st.chat_input("직업과 카드 3장, 또는 덱 목록을 붙여 넣으세요 (예: 드루이드, A / B / C 중 뭐 고를까?)"):
    handle_user_message(prompt, groq_api_key, selected_model)
    st.rerun()
