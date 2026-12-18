# Java FTP Client

Java 소켓으로 FTP 프로토콜(RFC 959)을 직접 구현한 GUI 클라이언트입니다.
외부 FTP 라이브러리 없이 제어 연결과 데이터 연결을 직접 열고, 서버 응답 코드를 해석해 파일을 주고받습니다.

- 과목: 컴퓨터네트워크 (세종대학교 컴퓨터공학과)
- 기간: 2024년 10월 ~ 11월
- 형태: 팀 프로젝트 (원본 저장소: [1l1l1mountain/NetworkProject](https://github.com/1l1l1mountain/NetworkProject))
- 담당 역할: <!-- 직접 맡은 부분을 적어주세요. 예: PASV 모드, put/get 구현 -->

## 기술 스택

Java, Socket API, Swing

## 주요 기능

| 버튼 | FTP 명령 | 설명 |
| --- | --- | --- |
| Login | `USER`, `PASS` | 서버 접속 후 로그인 (220 → 331 → 230 응답 확인) |
| ls | `PASV`, `LIST` | 현재 디렉토리 목록 조회 |
| cd | `CWD` | 디렉토리 이동 |
| put | `TYPE I`, `PASV`, `STOR` | 로컬 파일 업로드 (업로드 진행률 표시) |
| get | `PASV`, `RETR` | 서버 파일 다운로드 |
| mkdir | `MKD` | 디렉토리 생성 |
| rmdir | `RMD` | 디렉토리 삭제 |
| delete | `DELE` | 파일 삭제 |
| quit | `QUIT` | 연결 종료 |

## 동작 방식

1. `NetStream`이 서버의 21번 포트로 **제어 연결**을 열고, 명령과 응답을 한 줄씩 주고받습니다.
2. 파일이나 목록을 주고받을 때는 `PASV` 명령을 보냅니다. 서버 응답 `227 (h1,h2,h3,h4,p1,p2)`에서 IP와 포트(`p1 × 256 + p2`)를 계산합니다.
3. 계산한 주소로 **데이터 연결**을 따로 열어 실제 데이터를 전송합니다.
4. 각 단계에서 응답 코드(150 전송 시작, 226 전송 완료 등)를 확인하고, 예상과 다르면 오류를 표시합니다.

## 프로젝트 구조

```
src/
├── Main.java          # 진입점, 로그인 화면 실행
├── LoginUI.java       # 로그인 화면, USER/PASS 처리
├── CommandUI.java     # 명령 버튼 화면, 결과 출력
├── NetStream.java     # 제어 연결 소켓과 송수신
├── PASV.java          # 수동 모드 진입, 데이터 연결 주소 계산
├── LsUI.java  GetUI.java  PutUI.java
└── CdUI.java  MkdirUI.java  RmdirUI.java  DeleteUI.java
ftp_test_server.py     # 로컬 실행 확인용 간단한 테스트 FTP 서버
run_server.bat         # 테스트 서버 실행 (Windows)
run_client.bat         # 클라이언트 컴파일 및 실행 (Windows)
```

## 실행 방법 (Windows)

1. `run_server.bat`을 실행해 테스트 FTP 서버를 켭니다. (Python 3 필요)
2. `run_client.bat`을 실행해 클라이언트를 컴파일하고 실행합니다. (JDK 11 이상 필요)
3. 로그인 화면에 아래처럼 입력합니다.
   - Website: `127.0.0.1`
   - Username, Password: 아무 값

실제 FTP 서버에 접속할 때는 Website에 서버 주소를 입력하면 됩니다.

## 배운 점

- 하나의 서비스가 제어 연결과 데이터 연결, 두 개의 TCP 연결을 함께 쓰는 구조를 직접 구현하며 이해했습니다.
- 응답 코드 기반 프로토콜에서 각 단계의 응답을 확인하지 않으면 다음 명령이 꼬인다는 것을 경험했습니다.
