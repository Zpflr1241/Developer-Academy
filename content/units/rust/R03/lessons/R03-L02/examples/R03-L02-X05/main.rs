fn main() {
    let balance: i32 = -20;

    // 두 가드가 모든 정수를 덮는 것처럼 보이지만 컴파일러는 가드를 철저성 판단에 쓰지 않는다.
    let state = match balance {
        b if b < 0 => "적자",
        b if b >= 0 => "흑자",
    };
    println!("{}", state);
}
