/// 가로 `width`, 세로 `height`인 직사각형의 둘레를 반환한다.
pub fn rectangle_perimeter(width: i32, height: i32) -> i32 {
    2 * (width + height)
}

/// 전체 `total_seconds`초 중 `elapsed_seconds`초가 지났을 때 남은 초를 반환한다.
pub fn remaining_seconds(total_seconds: i32, elapsed_seconds: i32) -> i32 {
    total_seconds - elapsed_seconds
}

/// 두 수의 평균을 구하되 소수점 이하는 버린 정수로 반환한다. 예: (3, 4) -> 3
pub fn average_floor(a: i32, b: i32) -> i32 {
    (a + b + 1) / 2
}

/// 섭씨 온도 `celsius`를 화씨로 바꾼 정수를 반환한다. 소수점 이하는 버린다. 예: 37 -> 98
pub fn celsius_to_fahrenheit(celsius: i32) -> i32 {
    celsius * 9 / 5 + 32
}
