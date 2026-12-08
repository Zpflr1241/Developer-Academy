use std::io::Read;

fn main() {
    // 입력 읽기: 강의 R01-L04의 관용구 (b)를 주어진 그대로 사용한다.
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let price: i64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let qty: i64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    let total = price * qty;
    let summary = format("{} x {} = {}", price, qty, total);

    // 출력: 문제 설명의 출력 형식 네 줄을 만든다.
    println!("단가 [{:>8}]", price);
    println!("수량 [{:<8}]", quantity);
    println!("합계 [{:08}]", total, qty);
    println!("{}", summary);
}
