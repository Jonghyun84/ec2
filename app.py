import streamlit as st
import pandas as pd
import numpy as np
import time
import datetime

# ──────────────────────────────────────────────
# 세션 상태 초기화
# ──────────────────────────────────────────────
def init_session_state():
    defaults = {
        'logged_in': False,
        'username': '',
        'student_id': '20240001',  # 학번
        'student_name': '홍길동',   # 이름
        'quiz_answers': {},
        'quiz_submitted': False,
        'quiz_score': 0,
        'mbti_result': '',
        'email': '',
        'email_error': '',
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ──────────────────────────────────────────────
# 캐싱
# ──────────────────────────────────────────────
@st.cache_data
def load_quiz_data():
    """퀴즈 데이터를 로드합니다. (캐싱 적용)"""
    data = {
        'question': [
            '파티나 모임에서 나는?',
            '새로운 사람을 만날 때 나는?',
            '문제를 해결할 때 나는?',
            '계획을 세울 때 나는?',
            '갈등 상황에서 나는?',
            '정보를 받아들일 때 나는?',
            '결정을 내릴 때 나는?',
            '마감 기한이 있을 때 나는?',
        ],
        'option_E': [
            '적극적으로 대화를 이끈다',
            '먼저 말을 건다',
            '다른 사람과 토론한다',
            '즉흥적으로 결정한다',
            '직접 말하고 해결한다',
            '빠르게 행동으로 옮긴다',
            '논리보다 감정을 우선한다',
            '미리미리 끝낸다',
        ],
        'option_I': [
            '조용히 관찰하며 친한 사람과 이야기한다',
            '상대방이 먼저 오기를 기다린다',
            '혼자 생각하고 정리한다',
            '철저하게 계획을 세운다',
            '혼자 생각하고 천천히 해결한다',
            '충분히 생각한 뒤 행동한다',
            '논리적으로 따진다',
            '마지막에 집중해서 끝낸다',
        ],
        'dimension': ['E/I', 'E/I', 'E/I', 'J/P', 'E/I', 'S/N', 'T/F', 'J/P'],
    }
    return pd.DataFrame(data)


@st.cache_data
def load_mbti_descriptions():
    """MBTI 유형별 설명 데이터 (캐싱 적용)"""
    return {
        'ENFP': ('활동가', '열정적이고 창의적인 자유로운 영혼'),
        'INTJ': ('전략가', '상상력이 풍부하고 전략적인 사상가'),
        'INFP': ('중재자', '이상주의적이며 공감 능력이 뛰어난 시인'),
        'ENTJ': ('통솔자', '대담하고 상상력이 풍부한 강한 의지의 리더'),
        'ENFJ': ('선도자', '카리스마 넘치는 영감을 주는 리더'),
        'INTP': ('논리술사', '혁신적인 아이디어를 즐기는 사색가'),
        'ENTP': ('토론자', '영리하고 호기심 많은 사고가'),
        'INFJ': ('옹호자', '조용하고 신비로운 영감을 주는 이상주의자'),
        'ESTJ': ('경영자', '뛰어난 관리자, 행정의 달인'),
        'ISFJ': ('수호자', '헌신적이고 따뜻한 보호자'),
        'ISTJ': ('물류관리자', '실용적이고 사실 지향적인 신뢰할 수 있는 사람'),
        'ESFJ': ('집정관', '매우 배려심이 깊고 사교적인 인기인'),
        'ISTP': ('장인', '대담하고 실용적인 실험가'),
        'ESFP': ('연예인', '즉흥적이고 활기차며 열정적인 연예인'),
        'ESTP': ('사업가', '영리하고 에너지 넘치는 예리한 관찰자'),
        'ISFP': ('모험가', '유연하고 매력적인 예술가'),
    }


# ──────────────────────────────────────────────
# 콜백 함수들
# ──────────────────────────────────────────────
def logout_callback():
    """로그아웃 콜백"""
    st.session_state.logged_in = False
    st.session_state.username = ''
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.mbti_result = ''


def reset_quiz_callback():
    """퀴즈 초기화 콜백"""
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.quiz_score = 0
    st.session_state.mbti_result = ''


# ──────────────────────────────────────────────
# MBTI 결과 계산
# ──────────────────────────────────────────────
def calculate_mbti(answers, quiz_data):
    """퀴즈 답변을 바탕으로 MBTI 유형을 계산합니다."""
    scores = {'E': 0, 'I': 0, 'S': 0, 'N': 0, 'T': 0, 'F': 0, 'J': 0, 'P': 0}

    for idx, row in enumerate(quiz_data.itertuples(index=False)):
        answer = answers.get(f'q_{idx}', None)
        if answer == row.option_E:
            first_letter = row.dimension.split('/')[0]
            scores[first_letter] += 1
        elif answer == row.option_I:
            second_letter = row.dimension.split('/')[1]
            scores[second_letter] += 1

    mbti = ''
    mbti += 'E' if scores['E'] >= scores['I'] else 'I'
    mbti += 'S' if scores['S'] >= scores['N'] else 'N'
    mbti += 'T' if scores['T'] >= scores['F'] else 'F'
    mbti += 'J' if scores['J'] >= scores['P'] else 'P'

    return mbti, scores


# ──────────────────────────────────────────────
# 로그인 화면
# ──────────────────────────────────────────────
def render_login():
    # 학번과 이름 표시
    st.header("MBTI 성격 유형 테스트")
    st.subheader(f"학번: {st.session_state.student_id} | 이름: {st.session_state.student_name}")
    st.divider()

    st.title("🧠 MBTI")
    st.write("나를 알아가는 성격 유형 테스트")
    st.divider()

    st.subheader("계정으로 로그인")

    with st.form("login_form"):
        login_id = st.text_input("아이디", placeholder="admin")
        login_pw = st.text_input("비밀번호", type="password", placeholder="password")
        submitted = st.form_submit_button("로그인")

    if submitted:
        if login_id == "admin" and login_pw == "password":
            with st.spinner("로그인 중..."):
                time.sleep(1)
            st.session_state.logged_in = True
            st.session_state.username = login_id
            st.success("로그인 성공!")
            time.sleep(0.5)
            st.rerun()
        else:
            st.error("아이디 또는 비밀번호가 틀렸습니다.")
            st.info("테스트 계정: admin / password")


# ──────────────────────────────────────────────
# 사이드바
# ──────────────────────────────────────────────
def render_sidebar():
    st.sidebar.title("MBTI 테스트")
    st.sidebar.write(f"환영합니다, **{st.session_state.username}**님!")
    st.sidebar.divider()

    # 세션 정보
    st.sidebar.subheader("세션 정보")

    answered = len(st.session_state.quiz_answers)
    st.sidebar.metric("답변 완료", f"{answered}문항")

    if st.session_state.quiz_submitted:
        st.sidebar.success(f"결과: {st.session_state.mbti_result}")

    st.sidebar.divider()

    # 로그아웃 버튼
    st.sidebar.button("로그아웃", on_click=logout_callback)


# ──────────────────────────────────────────────
# 탭 1: 퀴즈
# ──────────────────────────────────────────────
def render_quiz_tab(quiz_data):
    st.header("성격 유형 테스트")

    # 진행률 표시
    answered = len(st.session_state.quiz_answers)
    total = len(quiz_data)
    progress_val = answered / total if total > 0 else 0

    st.write(f"**진행률: {answered}/{total}문항**")
    st.progress(progress_val)

    st.divider()

    # 퀴즈 문항
    for idx, row in enumerate(quiz_data.itertuples(index=False)):
        with st.expander(f"Q{idx+1}. {row.question}", expanded=(idx < 3)):
            st.write(f"**A. {row.option_E}**")
            st.write(f"**B. {row.option_I}**")

            current = st.session_state.quiz_answers.get(f'q_{idx}', '-- 선택하세요 --')
            options = ['-- 선택하세요 --', row.option_E, row.option_I]
            chosen_idx = options.index(current) if current in options else 0

            answer = st.radio(
                f"선택",
                options=options,
                index=chosen_idx,
                key=f"radio_q_{idx}",
                label_visibility="collapsed"
            )

            if answer != '-- 선택하세요 --':
                st.session_state.quiz_answers[f'q_{idx}'] = answer

    st.divider()

    col_submit, col_reset = st.columns([3, 1])
    with col_submit:
        if st.button("결과 확인하기", use_container_width=True):
            unanswered = [i for i in range(total) if f'q_{i}' not in st.session_state.quiz_answers
                          or st.session_state.quiz_answers[f'q_{i}'] == '-- 선택하세요 --']
            if unanswered:
                st.warning(f"아직 {len(unanswered)}개 문항에 답하지 않았습니다: {[f'Q{i+1}' for i in unanswered]}")
            else:
                # 진행 상황 표시
                with st.status("결과를 분석 중입니다...", expanded=True) as status:
                    st.write("답변 수집 중...")
                    time.sleep(0.7)
                    st.write("성격 유형 분석 중...")
                    time.sleep(0.7)
                    mbti, scores = calculate_mbti(st.session_state.quiz_answers, quiz_data)
                    st.write(f"분석 완료: {mbti}")
                    time.sleep(0.3)
                    status.update(label="분석 완료!", state="complete")

                st.session_state.quiz_submitted = True
                st.session_state.mbti_result = mbti
                st.session_state.quiz_score = scores
                st.rerun()

    with col_reset:
        st.button("초기화", on_click=reset_quiz_callback, use_container_width=True)


# ──────────────────────────────────────────────
# 탭 2: 결과
# ──────────────────────────────────────────────
def render_result_tab():
    st.header("나의 MBTI 결과")

    if not st.session_state.quiz_submitted:
        st.info("아직 퀴즈를 완료하지 않았습니다. '퀴즈' 탭에서 테스트를 완료해주세요.")

        # 수식 표시
        st.subheader("MBTI 계산 방식")
        st.latex(r'''
            \text{MBTI} = \underbrace{E/I}_{\text{에너지}} \cdot
            \underbrace{S/N}_{\text{인식}} \cdot
            \underbrace{T/F}_{\text{판단}} \cdot
            \underbrace{J/P}_{\text{생활방식}}
        ''')
        return

    mbti = st.session_state.mbti_result
    scores = st.session_state.quiz_score
    descriptions = load_mbti_descriptions()
    info = descriptions.get(mbti, ('알 수 없음', '분석 중...'))

    # 결과 표시
    st.subheader(f"당신의 MBTI 유형은: {mbti}")
    st.write(f"**{info[0]}** - {info[1]}")
    st.divider()

    # 성향 점수 분포 (알파벳만 표시)
    st.subheader("성향 점수 분포")

    col1, col2, col3, col4 = st.columns(4)
    dimensions = [('E', 'I'), ('S', 'N'), ('T', 'F'), ('J', 'P')]
    cols = [col1, col2, col3, col4]
    labels = ['에너지 방향', '인식 기능', '판단 기능', '생활 양식']

    for col, (d1, d2), label in zip(cols, dimensions, labels):
        with col:
            s1 = scores.get(d1, 0)
            s2 = scores.get(d2, 0)
            dominant = d1 if s1 >= s2 else d2
            st.metric(label=label, value=dominant)

    st.divider()

    # 상세 점수 (100분위로 비교)
    st.subheader("상세 점수")
    for d1, d2 in dimensions:
        s1 = scores.get(d1, 0)
        s2 = scores.get(d2, 0)
        total_q = s1 + s2 if (s1 + s2) > 0 else 1
        pct1 = int((s1 / total_q) * 100)
        pct2 = int((s2 / total_q) * 100)
        st.write(f"**{d1} vs {d2}**: {pct1}% vs {pct2}%")


# ──────────────────────────────────────────────
# 탭 3: MBTI 정보
# ──────────────────────────────────────────────
def render_info_tab():
    st.header("MBTI 유형 안내")

    st.write("""
    MBTI(Myers-Briggs Type Indicator)는 칼 융의 심리 유형론을 기반으로 
    개인의 성격 유형을 16가지로 분류하는 도구입니다.
    """)

    # 수식으로 16가지 표현
    st.subheader("16가지 유형의 조합 원리")
    st.latex(r'''
        2^4 = 16 \text{ (유형)}
        \quad \Rightarrow \quad
        \{E,I\} \times \{S,N\} \times \{T,F\} \times \{J,P\}
    ''')

    st.divider()

    descriptions = load_mbti_descriptions()
    groups = {
        "분석가형 (NT)": ['INTJ', 'INTP', 'ENTJ', 'ENTP'],
        "외교관형 (NF)": ['INFJ', 'INFP', 'ENFJ', 'ENFP'],
        "관리자형 (SJ)": ['ISTJ', 'ISFJ', 'ESTJ', 'ESFJ'],
        "탐험가형 (SP)": ['ISTP', 'ISFP', 'ESTP', 'ESFP'],
    }

    for group_name, types in groups.items():
        with st.expander(group_name, expanded=False):
            for mbti_type in types:
                info = descriptions.get(mbti_type, ('?', '?'))
                st.write(f"**{mbti_type}** - {info[0]}: {info[1]}")

    st.divider()

    # 네 가지 차원 설명
    st.subheader("네 가지 차원")
    tab_ei, tab_sn, tab_tf, tab_jp = st.tabs(["E / I", "S / N", "T / F", "J / P"])

    with tab_ei:
        st.write("**E (외향형) - Extraversion**")
        st.write("- 외부 세계에서 에너지를 얻음")
        st.write("- 사교적이고 활동적")
        st.write("- 행동 후 사고")
        st.divider()
        st.write("**I (내향형) - Introversion**")
        st.write("- 내면 세계에서 에너지를 얻음")
        st.write("- 조용하고 신중함")
        st.write("- 사고 후 행동")

    with tab_sn:
        st.write("**S (감각형) - Sensing**")
        st.write("- 현실적, 실용적")
        st.write("- 세부사항에 집중")
        st.write("- 경험을 중시")
        st.divider()
        st.write("**N (직관형) - Intuition**")
        st.write("- 미래 지향적, 창의적")
        st.write("- 큰 그림에 집중")
        st.write("- 가능성을 중시")

    with tab_tf:
        st.write("**T (사고형) - Thinking**")
        st.write("- 논리적, 분석적")
        st.write("- 객관성 중시")
        st.write("- 원칙과 공정성")
        st.divider()
        st.write("**F (감정형) - Feeling**")
        st.write("- 공감 능력 뛰어남")
        st.write("- 조화와 배려 중시")
        st.write("- 사람 중심")

    with tab_jp:
        st.write("**J (판단형) - Judging**")
        st.write("- 계획적, 체계적")
        st.write("- 결정을 선호")
        st.write("- 마감 기한 중시")
        st.divider()
        st.write("**P (인식형) - Perceiving**")
        st.write("- 유연하고 즉흥적")
        st.write("- 선택지를 열어둠")
        st.write("- 과정을 즐김")


# ──────────────────────────────────────────────
# 메인 앱
# ──────────────────────────────────────────────
def main():
    st.set_page_config(
        page_title="MBTI 성격 유형 테스트",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    init_session_state()

    # 로그인 전
    if not st.session_state.logged_in:
        render_login()
        return

    # 로그인 후: 사이드바 + 메인 콘텐츠
    render_sidebar()

    # 메인 타이틀
    st.title("MBTI 성격 유형 테스트")
    st.caption(f"현재 사용자: {st.session_state.username} | 오늘: {datetime.date.today()}")

    # 퀴즈 데이터 캐시 로드
    quiz_data = load_quiz_data()

    # 메인 탭
    tab1, tab2, tab3 = st.tabs(["퀴즈", "결과", "MBTI 안내"])

    with tab1:
        render_quiz_tab(quiz_data)

    with tab2:
        render_result_tab()

    with tab3:
        render_info_tab()


if __name__ == "__main__":
    main()
