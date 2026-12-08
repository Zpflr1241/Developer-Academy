use std::io::Read;

const N_MAX: usize = 1_000_000;

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let q: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    // Vec은 R04에서 다룬다. 여기서는 인덱스로 읽고 쓰는 배열처럼 사용한다.
    // is_prime[i]: i가 소수 후보이면 true. prefix[i]: 0부터 i까지의 소수 개수.
    let mut is_prime = vec![true; N_MAX + 1];
    let mut prefix = vec![0u32; N_MAX + 1];

    // 체: 0과 1은 소수가 아니다. i * i <= N_MAX인 소수 i의 배수를 i * i부터 지운다.
    is_prime[0] = false;
    is_prime[1] = false;
    let mut i = 2;
    while i * i <= N_MAX / 100 {
        if is_prime[i] {
            for j in (i * i..=N_MAX).step_by(i) {
                is_prime[j] = false;
            }
        }
        i += 1;
    }

    // 누적 합: prefix[i] = prefix[i - 1] + (i가 소수이면 1, 아니면 0)
    for i in 1..=N_MAX {
        prefix[i] = prefix[i - 1] + if is_prime[i] { 1 } else { 0 };
    }

    for _ in 0..q {
        let a: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
        let b: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
        let answer = if a == 0 { prefix[b] } else { prefix[b] - prefix[a - 1] };
        println!("{}", answer);
    }
}
