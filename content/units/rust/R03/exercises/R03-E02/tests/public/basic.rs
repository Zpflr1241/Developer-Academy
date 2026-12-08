use exercise::{age_band, char_kind, is_leap_year};

/// 숫자, 대문자, 소문자, 공백, 기타 문자를 각각 올바른 코드로 분류한다
#[test]
fn char_kind_classifies_each_kind() {
    assert_eq!(char_kind('7'), 1, "숫자 '7'");
    assert_eq!(char_kind('Q'), 2, "대문자 'Q'");
    assert_eq!(char_kind('m'), 3, "소문자 'm'");
    assert_eq!(char_kind(' '), 4, "공백 ' '");
    assert_eq!(char_kind('#'), 0, "기타 '#'");
}

/// 각 구간의 대표 나이가 올바른 구간 코드가 된다
#[test]
fn age_band_classifies_typical_ages() {
    assert_eq!(age_band(3), 0);
    assert_eq!(age_band(10), 1);
    assert_eq!(age_band(15), 2);
    assert_eq!(age_band(30), 3);
    assert_eq!(age_band(80), 4);
}

/// 4의 배수 해는 윤년이고 아닌 해는 평년이다
#[test]
fn is_leap_year_basic_rule() {
    assert!(is_leap_year(2024), "2024는 윤년");
    assert!(!is_leap_year(2023), "2023은 평년");
}
