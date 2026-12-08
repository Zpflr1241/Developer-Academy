// 값을 넣기 전의 변수를 읽으면 그 메모리에 무엇이 들어 있는지 정해져 있지 않다.
// Rust 컴파일러는 그런 읽기가 가능한 프로그램을 실행 파일로 만들지 않는다.
fn main() {
    let total: i32; // 선언만 하고 값은 아직 넣지 않았다
    let bonus = 5;

    println!("bonus = {}", bonus);
    println!("total = {}", total); // 값이 들어간 적 없는 total을 읽는다
}
