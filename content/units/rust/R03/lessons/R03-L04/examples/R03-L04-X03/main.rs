// 범위 패턴이 u8 의 값 공간 0..=255 를 빈틈없이 나눈다
fn grade(score: u8) -> char {
    match score {
        90..=255 => 'A',
        70..=89 => 'B',
        40..=69 => 'C',
        0..=39 => 'D',
    }
}

// (bool, bool) 의 곱 공간은 네 조합이다
fn gate(a: bool, b: bool) -> u8 {
    match (a, b) {
        (true, true) => 3,
        (true, false) => 2,
        (false, true) => 1,
        (false, false) => 0,
    }
}

fn main() {
    for s in [255u8, 90, 89, 70, 69, 40, 39, 0] {
        println!("{s} -> {}", grade(s));
    }
    for a in [true, false] {
        for b in [true, false] {
            println!("({a}, {b}) -> {}", gate(a, b));
        }
    }
}
