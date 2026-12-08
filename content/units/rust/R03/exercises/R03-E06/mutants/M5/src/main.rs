use std::io::Read;

const N_MAX: usize = 1_000_000;

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let q: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");


    for _ in 0..q {
        let a: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
        let b: usize = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
        let mut answer = 0;
        for n in a..=b {
            if n < 2 {
                continue;
            }
            let mut d = 2;
            let mut prime = true;
            while d * d <= n {
                if n % d == 0 {
                    prime = false;
                    break;
                }
                d += 1;
            }
            if prime {
                answer += 1;
            }
        }
        println!("{}", answer);
    }
}
