import streamlit as st
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="하스스톤 덱메이킹 어시스턴트",
    page_icon="🃏",
    layout="wide",
)

# 2. 상수 정의
CLASSES = [
    "선택 안 함",
    "도적",
    "드루이드",
    "마법사",
    "사냥꾼",
    "사제",
    "성기사",
    "술사",
    "전사",
    "흑마법사",
    "죽음의 기사",
    "악마사냥꾼",
]

MODEL_OPTIONS = [
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
]

SYSTEM_PROMPT = """
너는 하스스톤 덱메이킹 전문가야. 사용자가 덱 목록이나 덱 구성을 설명하면 덱을 분석하고, 사용자가 가지고 있지 않은 카드에 대해서는 그 카드가 덱에서 맡던 역할을 파악한 뒤 대체 카드를 추천해.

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
- 최신 패치와 현재 메타(유행 덱) 정보는 확실하지 않을 수 있다고 먼저 밝혀.
- 모르는 카드 이름이 나오면 모른다고 솔직히 말하고, 카드 이름을 다시 확인해 달라고 요청해.
- 추천은 단정하지 말고, 사용자의 플레이 스타일과 원하는 덱 콘셉트에 따라 달라질 수 있다고 덧붙여.

말투는 친절하지만 간결하게, 전문 용어는 처음 나올 때만 짧게 풀어서 설명해.
"""


def ask_groq(api_key: str, model: str, user_content: str) -> str:
    """Groq API를 호출해 덱메이킹 답변을 받아온다."""
    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.5,
        max_tokens=2048,
    )
    return completion.choices[0].message.content.strip()


# 3. 사이드바: API 키와 모델 설정
with st.sidebar:
    st.header("🔑 기본 설정")
    groq_api_key = st.text_input("Groq API Key", type="password")
    selected_model = st.selectbox("사용할 AI 모델", MODEL_OPTIONS, index=0)

    st.markdown("---")
    if st.button("🗑️ 분석 결과 지우기", use_container_width=True):
        st.session_state.pop("analysis", None)
        st.session_state.pop("replacement", None)
        st.rerun()

# 4. 메인 상단: 직업과 덱 입력 (두 탭이 공유)
st.title("🃏 하스스톤 덱메이킹 어시스턴트")
st.caption("덱을 분석하고, 없는 카드의 역할을 파악해 대체 카드를 추천합니다.")

col_class, col_space = st.columns([1, 2])
with col_class:
    hero_class = st.selectbox("직업", CLASSES)

deck_text = st.text_area(
    "덱 목록",
    height=250,
    key="deck_text",
    placeholder="예:\n2x 독사 소환 (3코스트)\n2x 얼음 화살 (1코스트)\n...",
)

st.markdown("---")

# 5. 탭: 덱 분석 / 대체 카드 추천
tab_analyze, tab_replace = st.tabs(["📋 덱 분석", "🔁 대체 카드 추천"])

# 5-1. 덱 분석 탭
with tab_analyze:
    if st.button("덱 분석하기", type="primary", use_container_width=True, key="btn_analyze"):
        if not groq_api_key:
            st.warning("⚠️ 왼쪽 사이드바에 Groq API Key를 입력해 주세요.")
        elif not deck_text.strip():
            st.warning("⚠️ 덱 목록을 먼저 입력해 주세요.")
        else:
            user_content = (
                f"[직업] {hero_class}\n"
                f"[덱 목록]\n{deck_text}\n\n"
                "이 덱을 분석해 줘."
            )
            with st.spinner("덱을 분석하는 중..."):
                try:
                    st.session_state["analysis"] = ask_groq(
                        groq_api_key, selected_model, user_content
                    )
                except Exception as e:
                    st.error(f"에러가 발생했습니다: {e}")

    if "analysis" in st.session_state:
        with st.container(border=True):
            st.subheader("분석 결과")
            st.markdown(st.session_state["analysis"])

# 5-2. 대체 카드 추천 탭
with tab_replace:
    missing_cards = st.text_input(
        "없는 카드 이름 (쉼표로 여러 장 구분 가능)",
        placeholder="예: 독사 소환, 얼음 화살",
    )

    if st.button("대체 카드 추천받기", type="primary", use_container_width=True, key="btn_replace"):
        if not groq_api_key:
            st.warning("⚠️ 왼쪽 사이드바에 Groq API Key를 입력해 주세요.")
        elif not missing_cards.strip():
            st.warning("⚠️ 없는 카드 이름을 입력해 주세요.")
        else:
            user_content = (
                f"[직업] {hero_class}\n"
                f"[현재 덱 목록]\n{deck_text or '(입력 없음)'}\n\n"
                f"[없는 카드] {missing_cards}\n\n"
                "각 없는 카드의 역할을 분석하고 대체 카드를 추천해 줘."
            )
            with st.spinner("대체 카드를 찾는 중..."):
                try:
                    st.session_state["replacement"] = ask_groq(
                        groq_api_key, selected_model, user_content
                    )
                except Exception as e:
                    st.error(f"에러가 발생했습니다: {e}")

    if "replacement" in st.session_state:
        with st.container(border=True):
            st.subheader("대체 카드 추천 결과")
            st.markdown(st.session_state["replacement"])
