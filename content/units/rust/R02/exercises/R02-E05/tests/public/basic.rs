use exercise::{bump_counter, drop_counter, next_seq, seq_distance};

/// 상한에 닿지 않으면 step만큼 그대로 오른다
#[test]
fn bump_adds_step_below_limit() {
    assert_eq!(bump_counter(10, 5, 100), 15);
}

/// 상한을 넘게 되면 상한에서 멈춘다
#[test]
fn bump_stops_at_limit() {
    assert_eq!(bump_counter(98, 5, 100), 100);
}

/// 0에 닿기 전에는 step만큼 내려간다
#[test]
fn drop_subtracts_step_above_zero() {
    assert_eq!(drop_counter(10, 3), 7);
}

/// 0 아래로 내려갈 만큼 빼면 0에서 멈춘다
#[test]
fn drop_stops_at_zero() {
    assert_eq!(drop_counter(3, 10), 0);
}

/// 시퀀스 번호는 하나씩 증가한다
#[test]
fn next_seq_increments() {
    assert_eq!(next_seq(0), 1);
    assert_eq!(next_seq(100), 101);
}

/// 같은 방향으로 가는 거리를 센다
#[test]
fn distance_forward() {
    assert_eq!(seq_distance(10, 15), 5);
}
