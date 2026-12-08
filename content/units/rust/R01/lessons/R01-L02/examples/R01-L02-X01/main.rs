// Cargo는 rustc를 호출할 때 Cargo.toml의 [package] 값과 타깃 정보를 환경 변수로 넘긴다.
// env!("이름")은 그 환경 변수를 컴파일하는 순간에 읽어 문자열로 박아 넣는 매크로다.
// 실행할 때 읽는 것이 아니므로 실행 파일 안에 이미 값이 들어 있다.
fn main() {
    // [package]의 name과 version
    println!("패키지 이름   : {}", env!("CARGO_PKG_NAME"));
    println!("패키지 버전   : {}", env!("CARGO_PKG_VERSION"));

    // version = "0.1.0"을 Cargo가 세 부분으로 나누어 넘긴 값
    println!("주.부.수 버전 : {} / {} / {}",
        env!("CARGO_PKG_VERSION_MAJOR"),
        env!("CARGO_PKG_VERSION_MINOR"),
        env!("CARGO_PKG_VERSION_PATCH"));

    // 지금 컴파일 중인 크레이트와 바이너리의 이름
    println!("크레이트 이름 : {}", env!("CARGO_CRATE_NAME"));
    println!("바이너리 이름 : {}", env!("CARGO_BIN_NAME"));
}
