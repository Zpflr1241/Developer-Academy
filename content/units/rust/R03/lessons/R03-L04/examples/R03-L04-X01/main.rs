fn main() {
    // for 로 쓴 반복
    let mut sum_for = 0;
    for i in 1..5 {
        sum_for += i * i;
    }

    // 같은 일을 카운터와 while 로 풀어 쓴 형태 (개념적 설명용 손질본)
    let mut sum_while = 0;
    let mut next = 1;
    while next < 5 {
        let i = next;
        sum_while += i * i;
        next += 1;
    }

    println!("for={sum_for}, while={sum_while}");

    // a..b 는 b 를 포함하지 않고, a..=b 는 포함한다
    let mut count_open = 0;
    for _ in 3..7 {
        count_open += 1;
    }
    let mut count_closed = 0;
    for _ in 3..=7 {
        count_closed += 1;
    }
    println!("3..7 -> {count_open}회, 3..=7 -> {count_closed}회");

    // 시작이 끝보다 크거나 같으면 값을 하나도 내지 않는다
    let mut count_empty = 0;
    for _ in 5..5 {
        count_empty += 1;
    }
    println!("5..5 -> {count_empty}회");
}
