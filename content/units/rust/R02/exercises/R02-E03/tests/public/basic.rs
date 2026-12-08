use exercise::{add_times, join_seconds, split_seconds};

/// 3661초는 1시간 1분 1초다
#[test]
fn split_known_value() {
    assert_eq!(split_seconds(3661), (1, 1, 1));
    assert_eq!(split_seconds(0), (0, 0, 0));
}

/// (시, 분, 초)를 총 초로 합친다
#[test]
fn join_known_value() {
    assert_eq!(join_seconds((1, 1, 1)), 3661);
    assert_eq!(join_seconds((0, 2, 5)), 125);
}

/// 분해했다가 다시 합치면 원래 값이 된다
#[test]
fn round_trip_preserves_value() {
    assert_eq!(join_seconds(split_seconds(7384)), 7384);
}

/// 두 시각을 더하면 초와 분의 올림이 시에 반영된다
#[test]
fn add_times_carries_into_hours() {
    assert_eq!(add_times((1, 30, 0), (0, 45, 30)), (2, 15, 30));
}
