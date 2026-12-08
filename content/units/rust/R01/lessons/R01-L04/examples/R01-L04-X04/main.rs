use std::io::Read;

fn main() {
    // 관용구 (b): 입력 전체를 읽어 공백으로 나눈 값을 차례로 꺼낸다
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();

    // 문자열 그대로 쓸 값은 parse 없이 꺼낸다
    let name = tokens.next().expect("값이 부족하다");
    // 정수로 쓸 값은 꺼낸 뒤 parse한다. 바꿀 타입은 변수 선언의 `: i64`가 정한다
    let first: i64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let second: i64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    println!("이름: {name}");
    println!("{first} + {second} = {}", first + second);
    println!("{first} * {second} = {}", first * second);
}
