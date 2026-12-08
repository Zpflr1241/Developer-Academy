// Rust 프로그램은 main 함수에서 실행을 시작한다.
// Java처럼 클래스로 감쌀 필요가 없고, main은 인자도 반환값도 없이 선언한다.
fn main() {
    // println!은 함수가 아니라 매크로다(이름 뒤의 느낌표). 자세한 서식은 R01-L04에서 다룬다.
    println!("Hello, Rust!");

    // let으로 값에 이름을 붙인다. 타입은 컴파일러가 추론한다(R02에서 정식으로 다룬다).
    let minor_releases = 96; // 1.0에서 1.96까지 부 버전이 올라간 횟수
    let weeks_per_release = 6; // stable 채널의 릴리스 주기
    let weeks = minor_releases * weeks_per_release;

    println!("1.0에서 1.96까지 약 {}주", weeks);
    println!("연 단위로는 약 {}년", weeks / 52);
}
