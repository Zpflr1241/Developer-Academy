use exercise::{average_score, lane_signal, weight_class};

/// 구간마다 대표 무게가 올바른 구간 코드가 된다
#[test]
fn weight_class_typical_values() {
    assert_eq!(weight_class(5), 1);
    assert_eq!(weight_class(30), 2);
    assert_eq!(weight_class(120), 3);
    assert_eq!(weight_class(230), 4);
}

/// 차량만 있거나 보행자만 있으면 각각 1과 2다
#[test]
fn lane_signal_single_presence() {
    assert_eq!(lane_signal(true, false), 1, "차량만 있음");
    assert_eq!(lane_signal(false, true), 2, "보행자만 있음");
}

/// 응시 인원이 있으면 합계를 인원으로 나눈 평균을 돌려준다
#[test]
fn average_score_regular_division() {
    assert_eq!(average_score(7, 2), 3.5);
    assert_eq!(average_score(9, 3), 3.0);
}
