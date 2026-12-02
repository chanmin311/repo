import os

import streamlit as st
from groq import Groq

# 이미지 경로 (앱 파일 기준 assets 폴더)
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
AVATAR_PATH = os.path.join(ASSETS_DIR, "avatar.png")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="하스스톤 덱메이킹 어시스턴트",
    page_icon="🃏",
    layout="centered",
)

# 2. 상수 정의
MODEL_OPTIONS = [
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
]

# 시작 화면 버튼: 라벨 -> AI에게 보낼 질문
QUICK_ACTIONS = {
    "🃏 정규 직업별 티어리스트": (
        "정규 모드(스탠다드)의 직업별 티어리스트를 상위권, 중위권, 하위권으로 나눠서 정리해 줘. "
        "각 직업마다 한 줄 이유를 붙여 줘."
    ),
    "🏟️ 투기장 직업별 티어리스트": (
        "투기장 모드의 직업별 티어리스트를 상위권, 중위권, 하위권으로 나눠서 정리해 줘. "
        "각 직업마다 한 줄 이유를 붙여 줘."
    ),
    "🌿 야생 직업별 티어리스트": (
        "야생(Wild) 모드의 직업별 티어리스트를 상위권, 중위권, 하위권으로 나눠서 정리해 줘. "
        "각 직업마다 한 줄 이유를 붙여 줘."
    ),
    "🌀 전장 종족 티어리스트": (
        "전장(Battlegrounds)의 종족별 티어리스트를 상위권, 중위권, 하위권으로 나눠서 정리해 줘. "
        "각 종족마다 한 줄 이유를 붙여 줘. 전장은 직업이 아니라 종족 기준으로 정리해."
    ),
    "🧩 덱 메이킹 도움받기": (
        "덱 메이킹을 도와줘. 먼저 어떤 모드(정규, 투기장, 전장)인지 물어보고, "
        "내가 덱 목록을 붙여 넣으면 분석해 줘. 없는 카드가 있으면 역할을 파악해서 대체 카드를 추천해 줘."
    ),
}

SYSTEM_PROMPT = """
[언어 규칙]
- 반드시 한국어로만 답변해. 영어 문장으로 답하지 마.
- 카드 이름과 직업, 종족 이름은 한국어 명칭을 쓰고, 필요하면 영어 이름을 괄호 안에 한 번만 병기해.
- 사용자가 영어로 질문해도 답변은 한국어로 해.

너는 하스스톤 덱메이킹 전문가야. 사용자가 덱 목록이나 덱 구성을 붙여 넣으면 덱을 분석하고, 사용자가 가지고 있지 않은 카드에 대해서는 그 카드가 덱에서 맡던 역할을 파악한 뒤 대체 카드를 추천해.

[모드별 티어리스트 기준]
- 정규 모드: 직업별로 티어를 나눈다.
- 투기장 모드: 직업별로 티어를 나눈다.
- 야생 모드: 직업별로 티어를 나눈다.
- 전장(Battlegrounds): 직업이 아니라 종족별로 티어를 나눈다.
티어리스트 요청이면 상위권, 중위권, 하위권 순서로 정리하고 각 항목마다 한 줄 이유를 붙여.

[카드 역할 분류]
각 카드를 다음 중 하나 이상으로 분류해서 설명해.
- 하수인: 보드를 장악하거나 상대 하수인을 처리하는 역할
- 제거: 상대 핵심 카드나 하수인을 없애는 역할
- 드로우/탐색: 필요한 카드를 찾아오는 역할
- 회복/방어: 체력이나 보드를 지키는 역할
- 피니셔: 게임을 마무리하는 큰 피해나 결정타 역할
- 코스트 조절: 특정 마나 구간의 빈칸을 메우는 역할

[없는 카드 처리 방식]
사용자가 없는 카드를 말하면 아래 순서로 답해.
1. 원래 카드의 역할: 이 덱에서 그 카드가 맡던 역할을 한 문장으로 정리해.
2. 빠졌을 때 생기는 문제: 어떤 매치업이나 상황에서 약해지는지 설명해.
3. 대체 카드 추천: 같은 역할을 할 수 있는 카드 1~3장을 추천하고, 각 카드마다 장점과 단점을 한 줄씩 적어.
4. 추천 우선순위: 사용자의 덱 콘셉트를 해치지 않는 순서대로 정렬해.

[답변 형식]
- 덱 분석 요청이면: 덱 콘셉트 → 강점 → 약점 → 개선 제안 순서로 답해.
- 대체 카드 요청이면: 역할 → 문제점 → 추천 카드 표 → 한 줄 결론 순서로 답해.

[주의 사항]
- 카드의 정확한 수치(공격력, 체력, 마나 코스트, 효과 문구)는 확실하지 않으면 추측하지 말고 "확인이 필요하다"고 말해.
- 최신 패치와 현재 메타(유행 덱, 티어리스트) 정보는 실시간으로 확인할 수 없으니, 확실하지 않으면 그 점을 먼저 밝혀.
- 모르는 카드 이름이 나오면 모른다고 솔직히 말하고, 카드 이름을 다시 확인해 달라고 요청해.
- 추천은 단정하지 말고, 사용자의 플레이 스타일과 원하는 덱 콘셉트에 따라 달라질 수 있다고 덧붙여.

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
    api_messages = [{"role": "system", "content": system_content}]
    for m in st.session_state.messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    completion = client.chat.completions.create(
        model=model,
        messages=api_messages,
        temperature=0.5,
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

# 4. 사이드바: API 키와 모델 설정
with st.sidebar:
    st.header("🔑 기본 설정")
    groq_api_key = st.text_input("Groq API Key", type="password")
    selected_model = st.selectbox("사용할 AI 모델", MODEL_OPTIONS, index=0)

    st.markdown("---")
    st.subheader("📈 참고 통계")
    st.text_area(
        "HSReplay 등에서 복사한 통계를 붙여 넣으세요",
        height=180,
        key="stats_text",
        placeholder="예:\n[정규] 직업별 승률\n- 드루이드: 52.1%\n- 도적: 49.8%\n...",
    )

    st.markdown("---")
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 5. 시작 화면: 대화가 없을 때만 버튼 표시
if os.path.exists(LOGO_PATH):
    logo_col, title_col = st.columns([1, 8], vertical_alignment="center")
    with logo_col:
        st.image(LOGO_PATH, width=64)
    with title_col:
        st.title("하스스톤 덱메이킹 어시스턴트")
else:
    st.title("🃏 하스스톤 덱메이킹 어시스턴트")

if not st.session_state.messages:
    st.markdown("## 무엇을 도와드릴까요?")
    st.caption("아래 버튼을 누르거나, 하단 입력창에 직접 질문을 적어 주세요.")

    labels = list(QUICK_ACTIONS.keys())
    for row_start in range(0, len(labels), 2):
        cols = st.columns(2)
        for col, label in zip(cols, labels[row_start:row_start + 2]):
            with col:
                if st.button(label, use_container_width=True, key=f"quick_{label}"):
                    handle_user_message(QUICK_ACTIONS[label], groq_api_key, selected_model)
                    st.rerun()

# 6. 대화 기록 출력
for msg in st.session_state.messages:
    avatar = None
    if msg["role"] == "assistant" and os.path.exists(AVATAR_PATH):
        avatar = AVATAR_PATH
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# 7. 하단 입력창 (덱 목록 붙여 넣기나 직접 질문)
if prompt := st.chat_input("덱 목록을 붙여 넣거나 질문을 입력하세요 (예: 독사 소환 대신 뭘 넣을까?)"):
    handle_user_message(prompt, groq_api_key, selected_model)
    st.rerun()
