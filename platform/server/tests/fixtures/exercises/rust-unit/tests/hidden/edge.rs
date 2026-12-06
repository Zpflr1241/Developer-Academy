use exercise::shout;

/// 빈 문자열은 길이 0만 남는다
#[test]
fn empty_string_gives_zero() {
    assert_eq!(shout(String::new()), "0");
}

/// 이미 대문자인 입력도 길이를 붙인다
#[test]
fn already_uppercase() {
    assert_eq!(shout(String::from("OK")), "OK2");
}
