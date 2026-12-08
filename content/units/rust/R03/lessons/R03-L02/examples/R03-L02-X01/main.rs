// 점수(0~100, 그 밖의 u8 값은 잘못된 입력)를 등급 문자로 바꾼다.
// 와일드카드 없이 u8의 모든 값을 범위로 덮는다.
fn grade(score: u8) -> char {
    match score {
        90..=100 => 'A',
        80..=89 => 'B',
        70..=79 => 'C',
        60..=69 => 'D',
        0..=59 => 'F',
        101..=255 => '?',
    }
}

fn main() {
    let scores = [100, 95, 90, 89, 70, 59, 0, 101];
    for s in scores {
        println!("{:>3}점 -> {}", s, grade(s));
    }

    // match는 값을 내는 표현식이다. 모든 갈래의 타입이 같아야 한다.
    let day = 6;
    let kind = match day {
        1 | 7 => 0,
        2..=6 => 1,
        _ => -1,
    };
    println!("day={} kind={}", day, kind);
}
