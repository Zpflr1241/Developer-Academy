use exercise::{max_with_index, repeat_append, sum_with};

/// 빈 벡터의 합은 0이고 벡터는 비어 있다
#[test]
fn sum_with_empty_vec() {
    assert_eq!(sum_with(Vec::new()), (Vec::new(), 0));
}

/// 음수 원소도 그대로 더한다
#[test]
fn sum_with_negative_values() {
    assert_eq!(sum_with(vec![-5, 3, -10, 4]), (vec![-5, 3, -10, 4], -8));
}

/// i32 범위를 넘는 큰 값도 i64로 더한다
#[test]
fn sum_with_large_values() {
    let big = 3_000_000_000_i64;
    assert_eq!(sum_with(vec![big, big]), (vec![big, big], 6_000_000_000));
}

/// 빈 벡터에서는 위치 -1을 반환한다
#[test]
fn max_with_index_empty_vec_gives_minus_one() {
    assert_eq!(max_with_index(Vec::new()), (Vec::new(), -1));
}

/// 최댓값이 여러 개이면 가장 앞 위치를 반환한다
#[test]
fn max_with_index_tie_gives_first_position() {
    assert_eq!(max_with_index(vec![1, 7, 3, 7]), (vec![1, 7, 3, 7], 1));
}

/// 원소가 하나뿐이면 위치는 0이다
#[test]
fn max_with_index_single_element() {
    assert_eq!(max_with_index(vec![-4]), (vec![-4], 0));
}

/// 모두 음수여도 가장 큰 값의 위치를 찾는다
#[test]
fn max_with_index_all_negative() {
    assert_eq!(max_with_index(vec![-9, -2, -7]), (vec![-9, -2, -7], 1));
}

/// 최댓값이 맨 앞에 있으면 위치는 0이다
#[test]
fn max_with_index_max_at_front() {
    assert_eq!(max_with_index(vec![8, 1, 2]), (vec![8, 1, 2], 0));
}

/// times가 0이면 벡터와 길이가 그대로다
#[test]
fn repeat_append_zero_times() {
    assert_eq!(repeat_append(vec![1, 2], 9, 0), (vec![1, 2], 2));
}

/// 빈 벡터에 추가하면 value만 times개 들어 있다
#[test]
fn repeat_append_on_empty_vec() {
    assert_eq!(repeat_append(Vec::new(), -3, 3), (vec![-3, -3, -3], 3));
}

/// 빈 벡터에 0번 추가하면 길이 0이다
#[test]
fn repeat_append_empty_and_zero() {
    assert_eq!(repeat_append(Vec::new(), 5, 0), (Vec::new(), 0));
}
