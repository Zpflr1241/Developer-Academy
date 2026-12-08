// 이 플랫폼은 모든 Rust 코드를 에디션 2024로 컴파일한다(Cargo.toml의 edition = "2024").
// 에디션 2024에서 gen은 예약어가 되어 그대로는 변수 이름으로 쓸 수 없다.
// 이름 앞에 r#을 붙이면 "이것은 키워드가 아니라 식별자"라고 컴파일러에 알리는
// 원시 식별자(raw identifier)가 되어 예약어와 같은 철자도 이름으로 쓸 수 있다.
fn main() {
    let r#gen = 3; // 세대(generation) 번호
    let next = r#gen + 1;

    // 원시 식별자는 철자만 키워드와 같을 뿐 평범한 변수다. 출력 문자열 안의 gen은 그냥 글자다.
    println!("gen = {}, next = {}", r#gen, next);
}
