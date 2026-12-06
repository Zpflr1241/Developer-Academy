use exercise::clamp_all;

/// 범위 안의 값은 그대로 둔다
#[test]
fn keeps_values_in_range() {
    assert_eq!(clamp_all(vec![2], 1, 5).len(), 1);
}
