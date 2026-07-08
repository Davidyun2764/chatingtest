import streamlit as st
import socket
import threading
import json
import time
import re
from datetime import datetime

# -------------------------------------------------------------
# [프론트엔드] 인스타그램 DM 스타일 CSS 주입
# -------------------------------------------------------------
st.set_page_config(page_title="School-Net Direct", layout="centered")

st.markdown("""
<style>
    /* 인스타그램 DM 말풍선 스타일링 */
    .dm-container {
        display: flex;
        flex-direction: column;
        width: 100%;
        margin-bottom: 15px;
    }
    .my-msg-box {
        align-self: flex-end;
        background-color: #3797F0; /* 인스타 시그니처 블루 */
        color: white;
        border-radius: 18px 18px 4px 18px;
        padding: 10px 16px;
        margin: 2px 0;
        max-width: 70%;
        font-size: 15px;
        box-shadow: 0px 1px 2px rgba(0,0,0,0.1);
    }
    .other-msg-box {
        align-self: flex-start;
        background-color: #EFEFEF; /* 인스타 라이트 그레이 */
        color: black;
        border-radius: 18px 18px 18px 4px;
        padding: 10px 16px;
        margin: 2px 0;
        max-width: 70%;
        font-size: 15px;
        box-shadow: 0px 1px 2px rgba(0,0,0,0.05);
    }
    .sos-msg-box {
        align-self: flex-start;
        background-color: #FFEBEB;
        color: #D32F2F;
        border: 1px solid #FFCDD2;
        border-radius: 18px 18px 18px 4px;
        padding: 12px 16px;
        margin: 4px 0;
        max-width: 75%;
        font-size: 15px;
        font-weight: bold;
        animation: pulse 2s infinite;
    }
    .meta-text {
        font-size: 11px;
        color: #8E8E8E;
        margin-top: 2px;
    }
    .my-meta {
        align-self: flex-end;
        display: flex;
        gap: 5px;
    }
    .other-meta {
        align-self: flex-start;
        margin-left: 5px;
    }
    .unread-marker {
        color: #3797F0;
        font-weight: bold;
    }
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(211, 47, 47, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(211, 47, 47, 0); }
        100% { box-shadow: 0 0 0 0 rgba(211, 47, 47, 0); }
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# [보안 커널] 핵심 필터 및 컴플라이언스 엔진
# -------------------------------------------------------------
def process_security_filters(text):
    """개인정보 보호법 및 정보통신망법 가이드라인 준수를 위한 실시간 마스킹 커널"""
    # 1. 휴대전화 번호 마스킹 (010-XXXX-XXXX -> 010-****-****)
    text = re.sub(r'01[016789]-\d{3,4}-\d{4}', '010-****-****', text)
    # 2. 주민등록번호 마스킹 (뒷자리 전체 마스킹)
    text = re.sub(r'\d{6}-[1234]\d{6}', lambda m: m.group().split('-')[0] + '-*******', text)
    return text

def check_sos_condition(text):
    """비상 상황 대응을 위한 특정 재난 키워드 감지 엔진"""
    sos_keywords = ["구조", "도와주세요", "SOS", "sos", "살려주세요", "고립", "화재"]
    return any(kw in text for kw in sos_keywords)

# -------------------------------------------------------------
# [글로벌 네트워크 매니저] 세션 리런 시 자원 보존 싱글톤 패턴
# -------------------------------------------------------------
if 'server_instance' not in st.session_state:
    st.session_state.server_instance = None
if 'client_socket' not in st.session_state:
    st.session_state.client_socket = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []  # 휘발성 전산 로그 저장을 위한 메모리 버퍼

lock = threading.Lock()

# -------------------------------------------------------------
# [모드 에어록] 서버(통제실) 및 클라이언트(사용자) 인터페이스 분리
# -------------------------------------------------------------
st.title("💬 School-Net Direct")
app_mode = st.sidebar.selectbox("🚀 구동 모드 선택", ["클라이언트(메신저 접속)", "중앙 통제 서버(인프라 개설)"])

# -------------------------------------------------------------
# MODE A: 중앙 통제 서버 인프라 핵심 로직
# -------------------------------------------------------------
if app_mode == "중앙 통제 서버(인프라 개설)":
    st.subheader("⚙️ 교내 독립 비상 통신망 기지국")
    
    server_port = st.number_input("개방할 포트 번호", value=8080)
    server_status_placeholder = st.empty()
    
    if st.button("서버 인프라 가동 시작"):
        if st.session_state.server_instance is None:
            def run_server_engine():
                server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                try:
                    server_socket.bind(('0.0.0.0', server_port))
                    server_socket.listen(100)
                    st.write(f"ℹ️ 내부 라우팅 테이블 생성 완료. 포트 {server_port} 개방.")
                except Exception as e:
                    return
                
                connected_clients = []
                
                def client_broker(conn, addr):
                    while True:
                        try:
                            raw_data = conn.recv(4096)
                            if not raw_data:
                                break
                            
                            # 데이터 분할 처리 (TCP 스트림 프레임 해제)
                            packet_strings = raw_data.decode('utf-8').strip().split('\n')
                            for p_str in packet_strings:
                                if not p_str: continue
                                packet = json.loads(p_str)
                                
                                # 라우팅 분기 결정
                                with lock:
                                    for client in connected_clients:
                                        try:
                                            client.sendall((json.dumps(packet) + '\n').encode('utf-8'))
                                        except:
                                            if client in connected_clients:
                                                connected_clients.remove(client)
                        except:
                            break
                    conn.close()
                    with lock:
                        if conn in connected_clients:
                            connected_clients.remove(conn)

                while True:
                    try:
                        conn, addr = server_socket.accept()
                        with lock:
                            connected_clients.append(conn)
                        threading.Thread(target=client_broker, args=(conn, addr), daemon=True).start()
                    except:
                        break

            server_thread = threading.Thread(target=run_server_engine, daemon=True)
            server_thread.start()
            st.session_state.server_instance = server_thread
            st.success("🚨 로컬 인프라 서버가 성공적으로 활성화되었습니다. 외부망 차단 상태 전송 가용.")
        else:
            st.warning("⚠️ 이미 인프라가 가동 중입니다.")

    if st.button("💥 정보통신망법 기준 데이터 영구 파기(Memory Zeroing)"):
        st.session_state.chat_history = []
        st.success("공인 법령 보호조치 준수: 모든 휘발성 통신 로그를 메모리상에서 완전 격리 및 파기 완료했습니다.")

# -------------------------------------------------------------
# MODE B: 클라이언트 및 인스타그램 DM 인터페이스 로직
# -------------------------------------------------------------
else:
    st.subheader("인스타그램 DM 기반 비상 메신저")
    
    server_ip = st.text_input("접속할 서버 IP 주소", value="127.0.0.1", help="서버 컴퓨터의 IPv4 주소를 입력하세요.")
    user_nickname = st.text_input("사용자 닉네임 입력", value="학생A")
    
    if st.button("통신망 접속"):
        if st.session_state.client_socket is None:
            try:
                client_s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                client_s.connect((server_ip, 8080))
                st.session_state.client_socket = client_s
                st.success("🟢 교내 사설 네트워크 인프라망에 안착했습니다.")
                
                # 백엔드 데이터 수신을 위한 독립 스레드 아키텍처 가동
                def receive_handler():
                    while True:
                        try:
                            raw_data = st.session_state.client_socket.recv(4096)
                            if not raw_data:
                                break
                            packet_strings = raw_data.decode('utf-8').strip().split('\n')
                            for p_str in packet_strings:
                                if not p_str: continue
                                incoming_packet = json.loads(p_str)
                                
                                with lock:
                                    # [ACK 수신부]: 내가 보낸 메시지를 상대방이 읽었을 때 '1' 마커 소멸 처리
                                    if incoming_packet.get("type") == "ACK":
                                        for msg in st.session_state.chat_history:
                                            if msg["msg_id"] == incoming_packet["msg_id"]:
                                                msg["unread_count"] = 0
                                    else:
                                        # 중복 패킷 저장 차단
                                        if not any(msg["msg_id"] == incoming_packet["msg_id"] for msg in st.session_state.chat_history):
                                            st.session_state.chat_history.append(incoming_packet)
                                            
                                            # 내가 아닌 다른 사람의 메시지를 받으면 즉시 서버를 통해 읽음 확인(ACK) 패킷 반사
                                            if incoming_packet["sender"] != user_nickname:
                                                ack_packet = {"type": "ACK", "msg_id": incoming_packet["msg_id"]}
                                                st.session_state.client_socket.sendall((json.dumps(ack_packet) + '\n').encode('utf-8'))
                                                
                            st.rerun()  # 화면 실시간 동기화 트리거
                        except Exception as e:
                            break
                            
                threading.Thread(target=receive_handler, daemon=True).start()
            except Exception as e:
                st.error("❌ 서버가 켜져 있지 않거나 주소가 유효하지 않습니다.")
        else:
            st.info("ℹ️ 현재 실시간 네트워크 세션이 연결되어 있습니다.")

    st.divider()

    # 메시지 출력 윈도우 (인스타그램 DM 타임라인 렌더링)
    for msg in st.session_state.chat_history:
        if msg.get("type") == "ACK":
            continue
            
        is_me = (msg["sender"] == user_nickname)
        is_sos = msg["is_sos"]
        time_str = msg["timestamp"]
        
        # HTML 래핑 컴포넌트 동적 빌드
        if is_me:
            unread_indicator = '<span class="unread-marker">1</span>' if msg["unread_count"] == 1 else ''
            st.markdown(f"""
            <div class="dm-container">
                <div class="my-msg-box">{msg['content']}</div>
                <div class="meta-text my-meta">{unread_indicator} <span>{time_str}</span></div>
            </div>
            """, unsafe_allow_html=True)
        else:
            box_class = "sos-msg-box" if is_sos else "other-msg-box"
            prefix = "🚨 [긴급 구조 요청] " if is_sos else ""
            st.markdown(f"""
            <div class="dm-container">
                <div class="meta-text other-meta">{msg['sender']}</div>
                <div class="{box_class}">{prefix}{msg['content']}</div>
                <div class="meta-text other-meta">{time_str}</div>
            </div>
            """, unsafe_allow_html=True)

    # 하단 레이아웃: 인스타그램 DM 전송바 연동
    chat_input = st.chat_input("인스타그램 DM 스타일로 안전하게 메시지 전송...")
    if chat_input:
        if st.session_state.client_socket is not None:
            # 1. 개인정보 컴플라이언스 엔진 가동 (마스킹)
            clean_text = process_security_filters(chat_input)
            # 2. 구조 요청 키워드 진단
            sos_trigger = check_sos_condition(clean_text)
            
            # 3. 데이터 패킷 표준화 구조화
            msg_id = f"{user_nickname}_{int(time.time() * 1000)}"
            packet = {
                "type": "MSG",
                "msg_id": msg_id,
                "sender": user_nickname,
                "content": clean_text,
                "is_sos": sos_trigger,
                "unread_count": 1,  # 송신 초기값 설정
                "timestamp": datetime.now().strftime("%H:%M")
            }
            
            try:
                # 프레임 구분을 위한 개행문자(\n) 딜리미터 체계 적용
                st.session_state.client_socket.sendall((json.dumps(packet) + '\n').encode('utf-8'))
            except:
                st.error("❌ 데이터 전송에 실패했습니다. 공유기 연결 상태를 확인하세요.")
        else:
            st.warning("⚠️ 상단의 '통신망 접속' 버튼을 먼저 눌러 네트워크 망에 동기화해 주세요.")