## 접근

다섯 문항은 두 가지 구분으로 풀린다. 하나는 **명령이 어디까지 일하는가**(검사, 빌드, 빌드 후 실행)이고, 다른 하나는 **파일을 누가 쓰는가**(사람이 쓰는 Cargo.toml과 src, cargo가 쓰는 Cargo.lock, 빌드가 만드는 target)다.

## 문항별 해설

- **Q1**: 실행 파일이 필요 없고 오류만 확인하려면 `cargo check`다. 기계어 생성과 링크를 건너뛰어 빌드보다 빠르다. rustc 1.96에서는 일부 lint 오류(`unconditional_panic` 등)가 `check`에서 보고되지 않았으므로 편집 중에는 `check`, 제출 전에는 `build`나 `test`로 확인한다.
- **Q2**: Cargo.lock이 정확한 의존성 버전을 기록한다. Cargo.toml은 허용 범위를 적은 설정이다.
- **Q3**: Cargo.toml, Cargo.lock, src/main.rs는 target 밖에 있어 남는다. 실행 파일과 중간 산출물은 target 아래에 있어 사라지고 다시 빌드하면 생긴다.
- **Q4**: `--release` 빌드는 `target/release/hello`에 만들어진다. Windows는 `hello.exe`다.
- **Q5**: 옵션 없는 `cargo build`는 dev 프로필이며 산출물은 `target/debug`에 놓인다.

## 복잡도와 대안

`cargo run`은 필요하면 먼저 빌드하고 실행하므로 개발 중 가장 자주 쓴다. 코드 모양만 자주 확인할 때는 `cargo check`가 빠르다. 최종 성능을 재거나 배포할 실행 파일을 만들 때는 `cargo build --release`를 쓴다.

## 배운 점

- check는 검사만, build는 실행 파일 생성까지, run은 생성 후 실행까지 한다.
- Cargo.toml은 사람이 쓰고 Cargo.lock은 cargo가 정확한 버전을 기록한다. target은 지워도 되는 산출물이다.
- 프로필 이름 dev의 산출물은 target/debug, release의 산출물은 target/release다.
