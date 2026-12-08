// usize::MAX는 usize 타입이 담을 수 있는 가장 큰 값이다(정수 타입은 R02에서 다룬다).
// 여기에 실행 시점에 정해지는 값을 더하면 결과가 표현 범위를 넘는다.
// 플랫폼은 dev 프로필로 빌드하므로 오버플로 검사가 켜져 있다.
fn main() {
    let count = std::env::args().count(); // 인자 없이 실행하면 1
    let max = usize::MAX;
    println!("max = {}", max);

    let next = max + count; // 표현 범위를 넘는 덧셈
    println!("next = {}", next);
}
