use std::io::Read;

fn main() {
    // 입력 읽기: 주어진 그대로 사용한다. 원리는 R05·R07에서 다룬다.
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let l: u64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let r: u64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let k: u64 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    // 구현할 부분: l, r, k로 [l, r] 안에 있는 k의 배수의 개수 count와 합 sum을 식으로 계산한다.
    // 개수는 u64에 들어가지만 합은 u64를 넘을 수 있으므로 sum의 타입과 계산 과정에 주의한다.
    let count: u64 = 0;
    let sum: u128 = 0;

    // 출력 틀: 주어진 그대로 사용한다.
    println!("{}", count);
    println!("{}", sum);
}
