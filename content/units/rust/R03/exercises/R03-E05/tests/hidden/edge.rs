use exercise::{
    accepts, classify, is_accepting, next_state, DIGIT, DOT, ERROR, FRACTION, INTEGER, OTHER,
    POINT, SIGN, SIGNED, START,
};

const ALL_KINDS: [u8; 4] = [SIGN, DIGIT, DOT, OTHER];

/// 숫자 범위의 양 끝 바로 바깥 문자와 숫자가 아닌 유니코드 문자는 OTHER이고 '0'과 '9'는 DIGIT이다
#[test]
fn classify_range_boundaries_and_non_ascii() {
    assert_eq!(classify('0'), DIGIT);
    assert_eq!(classify('9'), DIGIT);
    assert_eq!(classify('/'), OTHER);
    assert_eq!(classify(':'), OTHER);
    assert_eq!(classify(' '), OTHER);
    assert_eq!(classify(','), OTHER);
    assert_eq!(classify('가'), OTHER);
    assert_eq!(classify('５'), OTHER);
}

/// START에서는 부호와 숫자만 이어 갈 수 있고 점과 그 밖의 문자는 ERROR가 된다
#[test]
fn next_state_start_row() {
    assert_eq!(next_state(START, SIGN), SIGNED);
    assert_eq!(next_state(START, DIGIT), INTEGER);
    assert_eq!(next_state(START, DOT), ERROR);
    assert_eq!(next_state(START, OTHER), ERROR);
}

/// SIGNED에서는 숫자만 이어 갈 수 있고 부호가 또 나오거나 점이 나오면 ERROR가 된다
#[test]
fn next_state_signed_row() {
    assert_eq!(next_state(SIGNED, DIGIT), INTEGER);
    assert_eq!(next_state(SIGNED, SIGN), ERROR);
    assert_eq!(next_state(SIGNED, DOT), ERROR);
    assert_eq!(next_state(SIGNED, OTHER), ERROR);
}

/// INTEGER에서는 숫자는 그대로, 점은 POINT로 가고 부호는 ERROR가 된다
#[test]
fn next_state_integer_row() {
    assert_eq!(next_state(INTEGER, DIGIT), INTEGER);
    assert_eq!(next_state(INTEGER, DOT), POINT);
    assert_eq!(next_state(INTEGER, SIGN), ERROR);
    assert_eq!(next_state(INTEGER, OTHER), ERROR);
}

/// POINT에서는 숫자만 FRACTION으로 가고 FRACTION에서는 숫자만 FRACTION을 유지한다
#[test]
fn next_state_point_and_fraction_rows() {
    assert_eq!(next_state(POINT, DIGIT), FRACTION);
    assert_eq!(next_state(POINT, DOT), ERROR);
    assert_eq!(next_state(POINT, SIGN), ERROR);
    assert_eq!(next_state(POINT, OTHER), ERROR);
    assert_eq!(next_state(FRACTION, DIGIT), FRACTION);
    assert_eq!(next_state(FRACTION, DOT), ERROR);
    assert_eq!(next_state(FRACTION, SIGN), ERROR);
    assert_eq!(next_state(FRACTION, OTHER), ERROR);
}

/// ERROR 상태는 어떤 종류의 문자를 읽어도 ERROR에 머문다
#[test]
fn next_state_error_is_absorbing() {
    for kind in ALL_KINDS {
        assert_eq!(next_state(ERROR, kind), ERROR);
    }
}

/// 수락 상태는 INTEGER와 FRACTION 둘뿐이다
#[test]
fn is_accepting_only_integer_and_fraction() {
    assert!(is_accepting(INTEGER));
    assert!(is_accepting(FRACTION));
    assert!(!is_accepting(START));
    assert!(!is_accepting(SIGNED));
    assert!(!is_accepting(POINT));
    assert!(!is_accepting(ERROR));
}

/// 빈 문자열과 부호만 있는 문자열은 거부한다
#[test]
fn accepts_rejects_empty_and_lone_sign() {
    assert!(!accepts(""));
    assert!(!accepts("+"));
    assert!(!accepts("-"));
}

/// 정수부나 소수부에 숫자가 없는 점 표기는 거부한다
#[test]
fn accepts_rejects_dot_without_digits_on_both_sides() {
    assert!(!accepts("5."));
    assert!(!accepts("-5."));
    assert!(!accepts("."));
    assert!(!accepts(".5"));
    assert!(!accepts("+.5"));
    assert!(!accepts("-."));
}

/// 부호는 맨 앞에 한 번만 올 수 있다
#[test]
fn accepts_sign_only_once_at_front() {
    assert!(!accepts("1-2"));
    assert!(!accepts("5+"));
    assert!(!accepts("+-5"));
    assert!(!accepts("--1"));
    assert!(!accepts("1.-5"));
}

/// 점이 두 번 이상 나오면 거부한다
#[test]
fn accepts_rejects_second_dot() {
    assert!(!accepts("1..2"));
    assert!(!accepts("1.2."));
    assert!(!accepts("0.1.2"));
}

/// 공백, 한글, 지수 표기 같은 허용되지 않은 문자가 하나라도 있으면 거부한다
#[test]
fn accepts_rejects_disallowed_characters() {
    assert!(!accepts(" 12"));
    assert!(!accepts("12 "));
    assert!(!accepts("1 2"));
    assert!(!accepts("1,5"));
    assert!(!accepts("1e5"));
    assert!(!accepts("12가"));
    assert!(!accepts("３"));
}

/// 오류가 한 번 나면 뒤에 숫자가 이어져도 수락하지 않는다
#[test]
fn accepts_error_never_recovers() {
    assert!(!accepts("a1"));
    assert!(!accepts("+a5"));
    assert!(!accepts(".1"));
    assert!(!accepts("1+2"));
    assert!(!accepts("1.2.3.4"));
}

/// 앞의 0, 0만 있는 소수부, 아주 긴 숫자열도 문법대로 수락한다
#[test]
fn accepts_leading_zeros_and_long_digit_runs() {
    assert!(accepts("007"));
    assert!(accepts("0.000"));
    assert!(accepts("-0"));
    assert!(accepts("+0.0"));
    assert!(accepts("123456789012345678901234567890.0123456789"));
}
