use exercise::{append_tag, longer_of, push_squares};

/// 빈 문자열에도 하이픈과 0이 붙는다
#[test]
fn append_tag_on_empty_string_with_zero() {
    assert_eq!(append_tag(String::new(), 0), "-0");
}

/// 음수는 부호를 그대로 표기한다
#[test]
fn append_tag_keeps_negative_sign() {
    assert_eq!(append_tag(String::from("x"), -2), "x--2");
}

/// 두 자리 이상 숫자도 전부 붙는다
#[test]
fn append_tag_multi_digit_number() {
    assert_eq!(append_tag(String::from("v"), 120), "v-120");
}

/// n이 0이면 벡터가 그대로다
#[test]
fn push_squares_zero_leaves_vec_unchanged() {
    assert_eq!(push_squares(vec![5, 6], 0), vec![5, 6]);
}

/// n이 음수여도 벡터가 그대로다
#[test]
fn push_squares_negative_leaves_vec_unchanged() {
    assert_eq!(push_squares(vec![5], -3), vec![5]);
}

/// 빈 벡터에서 시작해도 제곱수가 순서대로 들어간다
#[test]
fn push_squares_from_empty_vec() {
    assert_eq!(push_squares(Vec::new(), 4), vec![1, 4, 9, 16]);
}

/// 빈 벡터에 n이 0이면 빈 벡터다
#[test]
fn push_squares_empty_and_zero() {
    assert_eq!(push_squares(Vec::new(), 0), Vec::<i32>::new());
}

/// 길이가 같으면 첫째 인자를 반환한다
#[test]
fn longer_of_tie_returns_first() {
    assert_eq!(longer_of(String::from("ab"), String::from("cd")), "ab");
}

/// 둘째가 더 길면 둘째를 반환한다
#[test]
fn longer_of_second_is_longer() {
    assert_eq!(longer_of(String::new(), String::from("a")), "a");
}

/// 둘 다 비어 있으면 빈 문자열이다
#[test]
fn longer_of_both_empty() {
    assert_eq!(longer_of(String::new(), String::new()), "");
}

/// 한글은 글자 수가 아니라 바이트 길이로 비교한다
#[test]
fn longer_of_compares_bytes_not_chars() {
    // "가나"는 6바이트(2글자), "abcd"는 4바이트(4글자)
    assert_eq!(longer_of(String::from("abcd"), String::from("가나")), "가나");
    // "가"는 3바이트, "abc"도 3바이트이므로 같다. 첫째를 반환한다.
    assert_eq!(longer_of(String::from("가"), String::from("abc")), "가");
}
