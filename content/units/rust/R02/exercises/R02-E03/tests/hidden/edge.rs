use exercise::{add_times, join_seconds, split_seconds};

/// 59초에서 60초, 3599초에서 3600초로 넘어가는 경계에서 각 칸이 올바르다
#[test]
fn split_at_minute_and_hour_boundaries() {
    assert_eq!(split_seconds(59), (0, 0, 59));
    assert_eq!(split_seconds(60), (0, 1, 0));
    assert_eq!(split_seconds(3599), (0, 59, 59));
    assert_eq!(split_seconds(3600), (1, 0, 0));
}

/// 시는 24에서 멈추지 않고 계속 커진다
#[test]
fn split_hours_are_not_capped_at_24() {
    assert_eq!(split_seconds(86399), (23, 59, 59));
    assert_eq!(split_seconds(86400), (24, 0, 0));
    assert_eq!(split_seconds(360_000), (100, 0, 0));
}

/// 분이 255를 넘는 값에서도 분은 0 이상 59 이하로 나온다
#[test]
fn split_minutes_stay_below_60_for_large_totals() {
    assert_eq!(split_seconds(18_000), (5, 0, 0));
    assert_eq!(split_seconds(123_456), (34, 17, 36));
}

/// 10^12초 근처의 큰 값도 정확히 분해한다
#[test]
fn split_huge_total() {
    assert_eq!(split_seconds(1_000_000_000_000), (277_777_777, 46, 40));
    assert_eq!(split_seconds(999_999_999_999), (277_777_777, 46, 39));
}

/// 분이 5 이상이어도 합치는 도중 panic이 나지 않는다
#[test]
fn join_minutes_do_not_overflow_u8() {
    assert_eq!(join_seconds((0, 30, 0)), 1800);
    assert_eq!(join_seconds((0, 59, 59)), 3599);
    assert_eq!(join_seconds((277_777_777, 46, 40)), 1_000_000_000_000);
}

/// 분해와 합치기를 여러 값에 대해 왕복해도 값이 보존된다
#[test]
fn round_trip_over_many_totals() {
    let totals = [0u64, 1, 59, 60, 61, 3599, 3600, 3661, 86399, 86400, 123_456, 999_999_999_999, 1_000_000_000_000];
    for total in totals {
        assert_eq!(join_seconds(split_seconds(total)), total, "total = {}", total);
    }
}

/// 합친 값을 다시 분해하면 원래 튜플이 된다
#[test]
fn round_trip_from_tuple() {
    let times = [(0u64, 0u8, 0u8), (3, 7, 9), (24, 59, 59), (100, 0, 1)];
    for time in times {
        assert_eq!(split_seconds(join_seconds(time)), time);
    }
}

/// 초만 넘치거나 분만 넘치는 경우도 올림이 정확하다
#[test]
fn add_times_carries_seconds_and_minutes() {
    assert_eq!(add_times((0, 0, 45), (0, 0, 30)), (0, 1, 15));
    assert_eq!(add_times((0, 45, 0), (0, 30, 0)), (1, 15, 0));
}

/// 올림이 연쇄되는 경우와 0 더하기를 처리한다
#[test]
fn add_times_chained_carry_and_zero() {
    assert_eq!(add_times((1, 59, 59), (0, 0, 1)), (2, 0, 0));
    assert_eq!(add_times((0, 0, 0), (0, 0, 0)), (0, 0, 0));
    assert_eq!(add_times((277_777_777, 46, 40), (0, 0, 0)), (277_777_777, 46, 40));
}
