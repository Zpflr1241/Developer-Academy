// cfg!(설정)은 컴파일할 때의 빌드 설정을 true 또는 false 상수로 바꿔 넣는 매크로다.
// 같은 소스라도 어떤 프로필로 빌드했는지에 따라 실행 파일에 들어가는 값이 달라진다.
fn main() {
    // dev 프로필에서는 켜지고 release 프로필에서는 꺼지는 설정
    println!("debug_assertions = {}", cfg!(debug_assertions));

    // cargo test가 테스트용으로 컴파일할 때만 켜지는 설정 (R01-L05에서 다룬다)
    println!("test             = {}", cfg!(test));

    // 계산 자체는 프로필과 무관하게 같은 결과를 낸다
    let width = 6;
    let height = 7;
    println!("area             = {}", width * height);
}
