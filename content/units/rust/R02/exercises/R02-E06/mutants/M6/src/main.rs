use std::io::Read;

fn main() {
    // 입력 읽기: 입력 전체를 읽어 공백으로 나눈 값을 차례로 꺼낸다.
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let l: u64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let r: u64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let k: u64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    // [l, r] 안의 가장 작은 배수는 k * first, 가장 큰 배수는 k * last다.
    let first = (l + k - 1) / k;
    let last = r / k;
    let count = last + 1 - first;
    let sum = (first as u128 + last as u128) * k as u128 / 2 * count as u128;

    println!("{}", count);
    println!("{}", sum);
}
