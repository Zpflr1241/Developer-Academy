use exercise::{max_with_index, repeat_append, sum_with};

/// 합과 함께 벡터를 그대로 돌려받는다
#[test]
fn sum_with_returns_vec_and_total() {
    assert_eq!(sum_with(vec![1, 2, 3]), (vec![1, 2, 3], 6));
}

/// 최댓값의 위치와 함께 벡터를 돌려받는다
#[test]
fn max_with_index_returns_vec_and_position() {
    assert_eq!(max_with_index(vec![3, 9, 2]), (vec![3, 9, 2], 1));
}

/// 돌려받은 벡터를 다시 함수에 넘겨 이어서 쓸 수 있다
#[test]
fn returned_vec_can_be_passed_on() {
    let (v, total) = sum_with(vec![4, 5, 6]);
    assert_eq!(total, 15);
    let (v, pos) = max_with_index(v);
    assert_eq!(pos, 2);
    assert_eq!(v, vec![4, 5, 6]);
}

/// 호출 뒤에도 쓸 수 있는 value와 times로 다시 추가하면 벡터와 길이가 이어진다
#[test]
fn copy_arguments_remain_usable_after_call() {
    let value = 7;
    let times = 2;
    let (v, len) = repeat_append(vec![1], value, times);
    assert_eq!((v.clone(), len), (vec![1, 7, 7], 3));
    // value와 times는 Copy이므로 위 호출 이후에도 그대로 쓸 수 있다.
    let (v, len) = repeat_append(v, value, times);
    assert_eq!(v, vec![1, 7, 7, 7, 7]);
    assert_eq!(len, 5);
    assert_eq!(value, 7);
    assert_eq!(times, 2);
}
