fn main() {
    let score = 85;

    // 두 갈래가 서로 다른 타입의 값을 낸다.
    let result = if score >= 60 { "합격" } else { 0 };
    println!("{}", result);
}
