fn sign(n: i32) -> i32 {
    // 범위 패턴만으로 i32 전체를 덮는다.
    match n {
        i32::MIN..=-1 => -1,
        0 => 0,
        1..=i32::MAX => 1,
    }
}

fn classify(n: i32) -> u8 {
    match n {
        // 가드: 패턴이 맞은 뒤에 조건을 한 번 더 검사한다.
        x if x % 2 == 0 && x > 100 => 1,
        // 이름 바인딩은 값을 변수에 담고, 가드와 함께 쓰면 조건을 붙일 수 있다.
        x if x < 0 => {
            let y = -x;
            // 블록 갈래의 값은 마지막 표현식이다.
            (y % 10) as u8 + 10
        }
        // 가드가 있는 갈래는 철저성 판단에 포함되지 않으므로 마지막은 가드 없는 갈래다.
        _ => 0,
    }
}

fn main() {
    for n in [-7, 0, 5, 200, 201] {
        println!("n={:>4} sign={:>2} class={}", n, sign(n), classify(n));
    }

    let letter = 'k';
    let group = match letter {
        'a' | 'e' | 'i' | 'o' | 'u' => "모음",
        'a'..='z' => "자음",
        _ => "소문자 아님",
    };
    println!("{} -> {}", letter, group);
}
