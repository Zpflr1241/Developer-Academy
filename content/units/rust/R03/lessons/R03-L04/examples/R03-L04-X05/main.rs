fn main() {
    let level = 3;
    // 한 갈래는 정수, 다른 갈래는 bool을 내서 match의 타입이 하나로 정해지지 않는다
    let label = match level {
        0..=2 => 10,
        _ => false,
    };
    println!("{label}");
}
