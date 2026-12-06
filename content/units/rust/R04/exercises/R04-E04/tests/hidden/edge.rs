use exercise::{describe, make_backup, name_report, summarize};

/// 빈 이름은 길이 0이다
#[test]
fn name_report_empty_name() {
    assert_eq!(name_report(String::new()), ": 0");
}

/// 길이는 글자 수가 아니라 바이트 수다
#[test]
fn name_report_counts_bytes_for_hangul() {
    assert_eq!(name_report(String::from("한글")), "한글: 6");
}

/// 대문자 모음은 세지 않는다
#[test]
fn describe_ignores_uppercase_vowels() {
    assert_eq!(describe(String::from("Apple")), "Apple: 모음 1개");
}

/// y는 모음으로 세지 않는다
#[test]
fn describe_does_not_count_y() {
    assert_eq!(describe(String::from("yummy")), "yummy: 모음 1개");
}

/// 빈 단어는 모음이 0개다
#[test]
fn describe_empty_word() {
    assert_eq!(describe(String::new()), ": 모음 0개");
}

/// 한글이 섞여도 영어 소문자 모음만 센다
#[test]
fn describe_mixed_with_hangul() {
    assert_eq!(describe(String::from("a가e")), "a가e: 모음 2개");
}

/// 빈 벡터는 개수 0과 빈 벡터를 반환한다
#[test]
fn summarize_empty_vec() {
    assert_eq!(summarize(Vec::new()), (Vec::new(), 0));
}

/// 중복 값은 모두 유지하고 음수와 0도 내림차순으로 정렬한다
#[test]
fn summarize_keeps_duplicates_and_negatives() {
    assert_eq!(summarize(vec![2, -1, 2, 0, -5]), (vec![2, 2, 0, -1, -5], 5));
}

/// 빈 문자열의 백업도 빈 문자열이다
#[test]
fn make_backup_empty_string() {
    assert_eq!(make_backup(String::new()), (String::new(), String::new()));
}

/// 원본과 백업은 서로 독립적인 값이다
#[test]
fn make_backup_values_are_independent() {
    let (mut original, backup) = make_backup(String::from("x"));
    original.push('y');
    assert_eq!(original, "xy");
    assert_eq!(backup, "x");
}
