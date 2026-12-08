use exercise::{age_band, char_kind, is_leap_year};

/// 숫자 범위의 양 끝은 숫자이고 바로 바깥 문자는 기타다
#[test]
fn char_kind_digit_range_ends() {
    assert_eq!(char_kind('0'), 1);
    assert_eq!(char_kind('9'), 1);
    assert_eq!(char_kind('/'), 0, "'0'의 바로 앞 문자");
    assert_eq!(char_kind(':'), 0, "'9'의 바로 뒤 문자");
}

/// 대문자 범위의 양 끝은 대문자이고 바로 바깥 문자는 기타다
#[test]
fn char_kind_upper_range_ends() {
    assert_eq!(char_kind('A'), 2);
    assert_eq!(char_kind('Z'), 2);
    assert_eq!(char_kind('@'), 0, "'A'의 바로 앞 문자");
    assert_eq!(char_kind('['), 0, "'Z'의 바로 뒤 문자");
}

/// 소문자 범위의 양 끝은 소문자이고 바로 바깥 문자는 기타다
#[test]
fn char_kind_lower_range_ends() {
    assert_eq!(char_kind('a'), 3);
    assert_eq!(char_kind('z'), 3);
    assert_eq!(char_kind('`'), 0, "'a'의 바로 앞 문자");
    assert_eq!(char_kind('{'), 0, "'z'의 바로 뒤 문자");
}

/// 공백은 스페이스, 탭, 줄바꿈 세 가지만 해당하고 다른 제어 문자는 기타다
#[test]
fn char_kind_whitespace_set() {
    assert_eq!(char_kind('\t'), 4, "탭");
    assert_eq!(char_kind('\n'), 4, "줄바꿈");
    assert_eq!(char_kind('\r'), 0, "캐리지 리턴은 기타");
}

/// ASCII가 아닌 문자는 글자나 숫자처럼 보여도 기타다
#[test]
fn char_kind_non_ascii_is_other() {
    assert_eq!(char_kind('가'), 0);
    assert_eq!(char_kind('é'), 0);
    assert_eq!(char_kind('٣'), 0);
}

/// 가장 작은 나이와 가장 큰 u8 값이 각각 첫 구간과 마지막 구간이다
#[test]
fn age_band_extreme_values() {
    assert_eq!(age_band(0), 0);
    assert_eq!(age_band(255), 4);
}

/// 구간 경계에서 마지막 나이와 다음 나이가 서로 다른 구간으로 갈린다
#[test]
fn age_band_boundaries_between_bands() {
    assert_eq!((age_band(6), age_band(7)), (0, 1));
    assert_eq!((age_band(12), age_band(13)), (1, 2));
    assert_eq!((age_band(18), age_band(19)), (2, 3));
    assert_eq!((age_band(64), age_band(65)), (3, 4));
}

/// 100의 배수이지만 400의 배수가 아닌 해는 평년이다
#[test]
fn is_leap_year_century_is_common() {
    assert!(!is_leap_year(1900));
    assert!(!is_leap_year(2100));
    assert!(!is_leap_year(100));
}

/// 400의 배수인 해는 윤년이다
#[test]
fn is_leap_year_four_hundred_multiple() {
    assert!(is_leap_year(2000));
    assert!(is_leap_year(1600));
    assert!(is_leap_year(400));
}

/// 가장 작은 해와 큰 해에서도 규칙이 같다
#[test]
fn is_leap_year_small_and_large_years() {
    assert!(!is_leap_year(1));
    assert!(is_leap_year(4));
    assert!(is_leap_year(9996));
    assert!(!is_leap_year(9999));
}
