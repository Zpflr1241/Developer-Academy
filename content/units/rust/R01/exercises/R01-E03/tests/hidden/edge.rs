use exercise::{average_floor, celsius_to_fahrenheit, rectangle_perimeter, remaining_seconds};

/// 가로와 세로가 0이면 둘레도 0이다
#[test]
fn perimeter_of_zero_sides() {
    assert_eq!(rectangle_perimeter(0, 0), 0);
}

/// 가로와 세로가 다르고 큰 값이어도 두 변을 모두 두 번씩 센다
#[test]
fn perimeter_of_large_rectangle() {
    assert_eq!(rectangle_perimeter(10000, 2500), 25000);
}

/// 지난 시간이 0이면 전체 시간이 그대로 남는다
#[test]
fn remaining_when_nothing_elapsed() {
    assert_eq!(remaining_seconds(86400, 0), 86400);
}

/// 전부 지나면 0초가 남는다
#[test]
fn remaining_when_all_elapsed() {
    assert_eq!(remaining_seconds(60, 60), 0);
}

/// 합이 홀수이면 평균의 소수점 이하를 버린다
#[test]
fn average_drops_fraction_for_odd_sum() {
    assert_eq!(average_floor(3, 4), 3);
}

/// 합이 1이면 평균은 0이다
#[test]
fn average_of_zero_and_one_is_zero() {
    assert_eq!(average_floor(0, 1), 0);
}

/// 두 수가 모두 홀수이면 각각 나눈 몫을 더한 값이 아니라 합을 2로 나눈 값이다
#[test]
fn average_of_two_odd_values_divides_the_sum() {
    assert_eq!(average_floor(5, 7), 6);
}

/// 큰 두 수의 평균도 같은 규칙으로 계산한다
#[test]
fn average_of_large_values() {
    assert_eq!(average_floor(1000000, 999999), 999999);
}

/// 섭씨 0도는 화씨 32도이다
#[test]
fn freezing_point_in_fahrenheit() {
    assert_eq!(celsius_to_fahrenheit(0), 32);
}

/// 곱한 뒤 나누므로 소수점 이하는 마지막에 버려진다
#[test]
fn fahrenheit_drops_fraction_after_multiplying() {
    assert_eq!(celsius_to_fahrenheit(37), 98);
    assert_eq!(celsius_to_fahrenheit(5), 41);
}

/// 범위의 위쪽 끝 값도 계산한다
#[test]
fn fahrenheit_of_upper_bound() {
    assert_eq!(celsius_to_fahrenheit(1000), 1832);
}
