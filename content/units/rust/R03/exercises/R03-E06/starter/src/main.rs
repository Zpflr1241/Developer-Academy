use std::io::Read;

const N_MAX: usize = 1_000_000;

// 입력을 읽는 부분과 Vec 선언, 출력 틀은 주어진 그대로 사용한다.
// 입력 처리는 R01-L04, Vec은 R04에서 다룬다. 여기서는 Vec을 인덱스로 읽고 쓰는 배열처럼 사용한다.
fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let q: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    // is_prime[i]: i가 소수 후보이면 true. 처음에는 모두 true다.
    // prefix[i]: 0부터 i까지(양 끝 포함)에 있는 소수의 개수. 처음에는 모두 0이다.
    let mut is_prime = vec![true; N_MAX + 1];
    let mut prefix = vec![0u32; N_MAX + 1];

    // 구현할 부분: 체를 구성한다. is_prime[0]과 is_prime[1]을 false로 하고,
    // 소수 i의 배수를 step_by로 지운다. 바깥 반복은 어디까지 필요하고 안쪽은 어디서 시작해야 하는가?

    // 구현할 부분: is_prime을 이용해 prefix를 채운다. prefix[i]는 prefix[i - 1]에서 i가 소수인지에 따라 늘어난다.

    for _ in 0..q {
        let a: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
        let b: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

        // 구현할 부분: prefix를 이용해 구간 [a, b]의 소수 개수를 구한다. a가 0일 때를 주의한다.
        let answer: u32 = 0;
        println!("{}", answer);
    }
}
