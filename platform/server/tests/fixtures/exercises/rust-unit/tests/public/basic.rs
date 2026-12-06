use exercise::shout;

/// 소문자 단어를 대문자로 바꾸고 길이를 붙인다
#[test]
fn uppercases_and_appends_length() {
    assert_eq!(shout(String::from("abc")), "ABC3");
}
