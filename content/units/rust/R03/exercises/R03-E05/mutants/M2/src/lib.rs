// 상수 정의는 주어진 그대로 사용한다(값을 바꾸지 않는다).
// 문자 종류 코드: 부호('+', '-'), ASCII 숫자('0'..='9'), 점('.'), 그 밖의 모든 문자
pub const SIGN: u8 = 0;
pub const DIGIT: u8 = 1;
pub const DOT: u8 = 2;
pub const OTHER: u8 = 3;

// 상태 코드. 각 상태가 어떤 입력까지 읽은 상태인지는 문제 명세의 표기 규칙을 본다.
pub const START: u8 = 0;
pub const SIGNED: u8 = 1;
pub const INTEGER: u8 = 2;
pub const POINT: u8 = 3;
pub const FRACTION: u8 = 4;
pub const ERROR: u8 = 5;

/// 문자 하나를 종류 코드(SIGN, DIGIT, DOT, OTHER)로 분류한다.
pub fn classify(c: char) -> u8 {
    match c {
        '+' | '-' => SIGN,
        '0'..='9' => DIGIT,
        '.' => DOT,
        _ => OTHER,
    }
}

/// 현재 상태에서 종류가 `kind`인 문자를 읽었을 때의 다음 상태를 돌려준다.
pub fn next_state(state: u8, kind: u8) -> u8 {
    match (state, kind) {
        (START, SIGN) => SIGNED,
        (START, DIGIT) => INTEGER,
        (SIGNED, DIGIT) => INTEGER,
        (INTEGER, DIGIT) => INTEGER,
        (INTEGER, DOT) => POINT,
        (INTEGER, SIGN) => INTEGER,
        (POINT, DIGIT) => FRACTION,
        (FRACTION, DIGIT) => FRACTION,
        _ => ERROR,
    }
}

/// 입력이 이 상태에서 끝났을 때 수락하는 상태이면 true를 돌려준다.
pub fn is_accepting(state: u8) -> bool {
    match state {
        INTEGER | FRACTION => true,
        _ => false,
    }
}

// 아래 함수는 주어진 그대로 사용한다. 문자열을 한 글자씩 꺼내는 `&str`과 `chars()`의 원리는 R04·R05·R10에서 다룬다.
/// 문자열 전체가 정수 또는 소수 표기이면 true를 돌려준다.
pub fn accepts(input: &str) -> bool {
    let mut state = START;
    for c in input.chars() {
        state = next_state(state, classify(c));
    }
    is_accepting(state)
}
