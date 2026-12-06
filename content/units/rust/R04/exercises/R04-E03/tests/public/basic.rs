use exercise::{append_tag, longer_of, push_squares};

/// 문자열 뒤에 하이픈과 숫자를 붙인다
#[test]
fn append_tag_adds_dash_and_number() {
    assert_eq!(append_tag(String::from("file"), 3), "file-3");
}

/// 기존 원소를 유지하고 뒤에 제곱수를 추가한다
#[test]
fn push_squares_keeps_existing_and_appends() {
    assert_eq!(push_squares(vec![10], 3), vec![10, 1, 4, 9]);
}

/// 더 긴 문자열을 반환한다
#[test]
fn longer_of_returns_longer_string() {
    assert_eq!(
        longer_of(String::from("apple"), String::from("fig")),
        "apple"
    );
    assert_eq!(longer_of(String::from("hi"), String::from("hello")), "hello");
}
