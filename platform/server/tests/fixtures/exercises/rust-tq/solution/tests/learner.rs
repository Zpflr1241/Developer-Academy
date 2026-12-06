use exercise::clamp_all;

/// 범위 안의 값은 그대로 둔다
#[test]
fn keeps_values_in_range() {
    assert_eq!(clamp_all(vec![2, 3], 1, 5), vec![2, 3]);
}

/// 하한보다 작은 값은 하한이 된다
#[test]
fn raises_to_lower_bound() {
    assert_eq!(clamp_all(vec![-4, 0], 1, 5), vec![1, 1]);
}

/// 상한과 같은 값은 그대로, 큰 값은 상한이 된다
#[test]
fn caps_at_upper_bound_inclusive() {
    assert_eq!(clamp_all(vec![5, 9], 1, 5), vec![5, 5]);
}
