fn main() {
    let temp = 23;

    // if는 값을 내는 표현식이다. 두 갈래의 타입은 같아야 한다.
    let label = if temp >= 30 {
        "덥다"
    } else if temp >= 20 {
        "따뜻하다"
    } else {
        "서늘하다"
    };
    println!("{}도: {}", temp, label);

    let abs = if temp < 0 { -temp } else { temp };
    println!("절댓값: {}", abs);

    // 조건은 bool이어야 한다. 정수는 비교식으로 bool로 바꾼다.
    let items = 0;
    if items != 0 {
        println!("항목이 있다");
    } else {
        println!("항목이 없다");
    }

    // 범위 반복의 횟수 세기
    let mut half_open = 0;
    for _i in 1..5 {
        half_open += 1;
    }
    let mut closed = 0;
    for _i in 1..=5 {
        closed += 1;
    }
    let mut empty = 0;
    for _i in 5..3 {
        empty += 1;
    }
    println!("1..5는 {}번, 1..=5는 {}번, 5..3은 {}번", half_open, closed, empty);
}
