use exercise::{average_score, lane_signal, weight_class};

/// 가장 작은 무게와 가장 큰 무게도 첫 구간과 마지막 구간으로 분류된다
#[test]
fn weight_class_smallest_and_largest_values() {
    assert_eq!(weight_class(0), 1);
    assert_eq!(weight_class(255), 4);
}

/// 구간 경계에서 마지막 값과 다음 값이 서로 다른 구간으로 갈린다
#[test]
fn weight_class_boundaries_between_classes() {
    assert_eq!((weight_class(9), weight_class(10)), (1, 2));
    assert_eq!((weight_class(49), weight_class(50)), (2, 3));
    assert_eq!((weight_class(199), weight_class(200)), (3, 4));
}

/// 차량도 보행자도 없으면 0이다
#[test]
fn lane_signal_nobody_present() {
    assert_eq!(lane_signal(false, false), 0);
}

/// 차량과 보행자가 모두 있으면 3이다
#[test]
fn lane_signal_both_present() {
    assert_eq!(lane_signal(true, true), 3);
}

/// 응시 인원이 0이면 합계와 관계없이 0.0이다
#[test]
fn average_score_zero_count_is_zero() {
    assert_eq!(average_score(0, 0), 0.0);
    assert_eq!(average_score(50, 0), 0.0);
}

/// 나누어떨어지지 않아도 소수 부분을 유지한다
#[test]
fn average_score_keeps_fraction() {
    assert_eq!(average_score(10, 4), 2.5);
    assert_eq!(average_score(1, 8), 0.125);
}

/// 합계가 0이면 인원이 있어도 평균은 0.0이다
#[test]
fn average_score_zero_total() {
    assert_eq!(average_score(0, 5), 0.0);
}
