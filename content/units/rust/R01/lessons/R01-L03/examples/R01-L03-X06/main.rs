// R01-L03-X04와 같은 범위 초과지만 이번에는 인덱스가 소스에 적힌 상수다.
// 컴파일러가 값을 추적할 수 있으면 이 접근이 반드시 실패한다는 것을 실행 전에 찾아낸다.
fn main() {
    let scores = [70, 85, 90];
    let index = 3; // 컴파일 시점에 이미 정해진 값

    let value = scores[index]; // 유효한 인덱스는 0, 1, 2뿐이다
    println!("value = {}", value);
}
