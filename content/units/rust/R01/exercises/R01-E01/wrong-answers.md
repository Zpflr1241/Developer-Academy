## 대표 오개념

1. **"오류만 확인하려고 cargo run이나 cargo build를 쓴다" (Q1에서 A, D 선택)**: build는 기계어 생성과 링크까지 해서 실행 파일을 만들고, run은 그 뒤 프로그램을 실행까지 하므로 입력을 기다리거나 부작용이 있을 수 있다. 실행 파일 없이 검사만 하려면 check가 가장 빠르다.
2. **"Cargo.toml이 정확한 버전을 정한다" (Q2에서 A 선택)**: Cargo.toml에는 사람이 적은 버전 요구 조건이 있고 그 조건 안에서 어떤 버전이 선택되었는지는 Cargo.lock이 기록한다.
3. **"target을 지우면 빌드 결과뿐 아니라 프로젝트 설정도 사라진다" (Q3에서 A, B, C 중 일부를 빠뜨림)**: target에는 빌드가 만든 것만 있고 소스와 설정은 그 밖에 있다. target은 언제든 지우고 다시 만들 수 있다.
4. **"release 빌드의 결과도 target/debug에 있다" (Q4에서 B 선택)**: 프로필마다 target 아래 디렉터리가 나뉜다. release 빌드는 target/release에 만든다.
5. **"기본 빌드는 release 프로필이다" (Q5에서 A나 B 선택)**: 옵션이 없으면 dev 프로필이다. 프로필 이름(dev)과 디렉터리 이름(debug)이 달라 target/release로 착각하기 쉽다.
