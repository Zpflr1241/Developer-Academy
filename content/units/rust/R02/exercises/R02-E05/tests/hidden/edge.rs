use exercise::{bump_counter, drop_counter, next_seq, seq_distance};

/// u8 범위를 넘는 합에서도 panic 없이 상한에서 멈춘다
#[test]
fn bump_survives_u8_overflow() {
    assert_eq!(bump_counter(250, 10, 255), 255);
    assert_eq!(bump_counter(255, 255, 255), 255);
    assert_eq!(bump_counter(200, 100, 220), 220);
}

/// 상한이 255보다 작을 때 큰 step도 상한에서 멈춘다
#[test]
fn bump_huge_step_with_small_limit() {
    assert_eq!(bump_counter(50, 255, 100), 100);
    assert_eq!(bump_counter(0, 255, 7), 7);
}

/// 상한에 정확히 닿는 경우와 이미 상한인 경우를 구분한다
#[test]
fn bump_exact_limit_and_already_at_limit() {
    assert_eq!(bump_counter(99, 1, 100), 100);
    assert_eq!(bump_counter(100, 1, 100), 100);
    assert_eq!(bump_counter(100, 0, 100), 100);
    assert_eq!(bump_counter(0, 0, 0), 0);
}

/// 0에 정확히 닿는 경우와 이미 0인 경우를 처리한다
#[test]
fn drop_zero_boundaries() {
    assert_eq!(drop_counter(0, 0), 0);
    assert_eq!(drop_counter(0, 1), 0);
    assert_eq!(drop_counter(5, 5), 0);
    assert_eq!(drop_counter(5, 4), 1);
}

/// u8 범위의 양 끝에서도 panic이 없다
#[test]
fn drop_extreme_values() {
    assert_eq!(drop_counter(255, 255), 0);
    assert_eq!(drop_counter(255, 0), 255);
    assert_eq!(drop_counter(0, 255), 0);
}

/// 65535 다음은 0으로 돌아가고 그 바로 앞은 65535다
#[test]
fn next_seq_wraps_at_max() {
    assert_eq!(next_seq(65534), 65535);
    assert_eq!(next_seq(65535), 0);
}

/// 목표가 출발점보다 작아 보여도 순환해서 앞으로 간 거리를 센다
#[test]
fn distance_across_wrap() {
    assert_eq!(seq_distance(65535, 0), 1);
    assert_eq!(seq_distance(65530, 5), 11);
    assert_eq!(seq_distance(10, 5), 65531);
}

/// 같은 번호는 0칸이고 한 바퀴에서 한 칸 모자란 거리는 65535다
#[test]
fn distance_zero_and_longest() {
    assert_eq!(seq_distance(7, 7), 0);
    assert_eq!(seq_distance(0, 65535), 65535);
    assert_eq!(seq_distance(1, 0), 65535);
}

/// next_seq와 seq_distance는 서로 일관된다
#[test]
fn next_seq_is_distance_one() {
    for seq in [0u16, 1, 40000, 65534, 65535] {
        assert_eq!(seq_distance(seq, next_seq(seq)), 1, "seq = {}", seq);
    }
}
