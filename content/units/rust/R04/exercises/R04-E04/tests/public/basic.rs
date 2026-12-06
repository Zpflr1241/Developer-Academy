use exercise::{describe, make_backup, name_report, summarize};

/// 이름과 바이트 길이를 보고 문자열로 만든다
#[test]
fn name_report_formats_name_and_len() {
    assert_eq!(name_report(String::from("rust")), "rust: 4");
}

/// 모음 개수를 세어 설명 문자열을 만든다
#[test]
fn describe_counts_vowels() {
    assert_eq!(describe(String::from("banana")), "banana: 모음 3개");
}

/// 내림차순 벡터와 원래 개수를 함께 반환한다
#[test]
fn summarize_sorts_descending_and_counts() {
    assert_eq!(summarize(vec![3, 1, 2]), (vec![3, 2, 1], 3));
}

/// 원본과 같은 내용의 백업을 만든다
#[test]
fn make_backup_returns_same_content_twice() {
    assert_eq!(
        make_backup(String::from("data")),
        (String::from("data"), String::from("data"))
    );
}
