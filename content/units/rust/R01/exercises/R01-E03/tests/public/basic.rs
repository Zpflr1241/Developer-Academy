use exercise::{average_floor, celsius_to_fahrenheit, rectangle_perimeter, remaining_seconds};

/// 가로 3, 세로 5인 직사각형의 둘레는 16이다
#[test]
fn perimeter_of_3_by_5() {
    assert_eq!(rectangle_perimeter(3, 5), 16);
}

/// 100초 중 30초가 지나면 70초가 남는다
#[test]
fn remaining_after_30_of_100() {
    assert_eq!(remaining_seconds(100, 30), 70);
}

/// 10과 20의 평균은 15이다
#[test]
fn average_of_10_and_20() {
    assert_eq!(average_floor(10, 20), 15);
}

/// 섭씨 100도는 화씨 212도이다
#[test]
fn boiling_point_in_fahrenheit() {
    assert_eq!(celsius_to_fahrenheit(100), 212);
}
