use exercise::{
    accepts, classify, next_state, DIGIT, DOT, FRACTION, INTEGER, OTHER, SIGN, SIGNED, START,
};

/// 부호, 숫자, 점, 그 밖의 문자를 각각 올바른 종류로 분류한다
#[test]
fn classify_basic_kinds() {
    assert_eq!(classify('+'), SIGN);
    assert_eq!(classify('-'), SIGN);
    assert_eq!(classify('7'), DIGIT);
    assert_eq!(classify('.'), DOT);
    assert_eq!(classify('x'), OTHER);
}

/// 시작 상태에서 부호나 숫자를 읽으면 각각 SIGNED와 INTEGER로 넘어간다
#[test]
fn next_state_from_start() {
    assert_eq!(next_state(START, SIGN), SIGNED);
    assert_eq!(next_state(START, DIGIT), INTEGER);
}

/// 정수부 뒤의 점과 소수부 숫자로 상태가 이어진다
#[test]
fn next_state_walks_a_decimal() {
    let after_dot = next_state(INTEGER, DOT);
    assert_eq!(next_state(after_dot, DIGIT), FRACTION);
    assert_eq!(next_state(FRACTION, DIGIT), FRACTION);
}

/// 부호가 있거나 없는 정수를 수락한다
#[test]
fn accepts_integers() {
    assert!(accepts("42"));
    assert!(accepts("-12"));
    assert!(accepts("+3"));
}

/// 점이 한 번 있고 양쪽에 숫자가 있는 소수를 수락한다
#[test]
fn accepts_decimals() {
    assert!(accepts("0.25"));
    assert!(accepts("+3.5"));
    assert!(accepts("-0.5"));
}

/// 숫자가 아닌 글자가 섞이거나 점이 두 번 나오면 거부한다
#[test]
fn rejects_obviously_invalid_text() {
    assert!(!accepts("abc"));
    assert!(!accepts("1.2.3"));
    assert!(!accepts("12x"));
}
