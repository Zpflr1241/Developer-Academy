// 문 상태를 정수 상수로 두면 패턴에 상수 이름을 쓸 수 있다
const CLOSED: u8 = 0;
const OPEN: u8 = 1;
const LOCKED: u8 = 2;

fn step(state: u8, input: char) -> u8 {
    match (state, input) {
        (CLOSED, 'o') => OPEN,
        (OPEN, 'c') => CLOSED,
        (CLOSED, 'l') => LOCKED,
        (LOCKED, 'u') => CLOSED,
        (s, _) => s, // 위의 어느 조합에도 해당하지 않으면 상태를 유지한다
    }
}

// @ 는 범위 조건을 검사하면서 값 자체도 이름에 묶는다
fn describe(n: u32) {
    match n {
        0 => println!("{n}: 영"),
        d @ 1..=9 => println!("{n}: 한 자리 수 {d}"),
        d @ (10 | 20 | 30) => println!("{n}: 십의 배수 {d}"),
        d => println!("{n}: 그 밖의 수 {d}"),
    }
}

// 튜플 안에 리터럴, 범위, 바인딩을 섞은 중첩 패턴
fn locate(p: (i32, i32)) {
    match p {
        (0, 0) => println!("{p:?}: 원점"),
        (x, 0) => println!("{p:?}: x축 위, x={x}"),
        (0, y) => println!("{p:?}: y축 위, y={y}"),
        (x @ 1..=9, y @ 1..=9) => println!("{p:?}: 한 자리 영역 ({x}, {y})"),
        (x, y) => println!("{p:?}: 그 밖 ({x}, {y})"),
    }
}

fn main() {
    let mut state = CLOSED;
    for input in ['o', 'l', 'c', 'l', 'x', 'u'] {
        let next = step(state, input);
        println!("상태 {state} + '{input}' -> {next}");
        state = next;
    }

    describe(0);
    describe(7);
    describe(20);
    describe(42);

    locate((0, 0));
    locate((5, 0));
    locate((0, -3));
    locate((4, 8));
    locate((4, 80));
}
