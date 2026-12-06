use exercise::split_at_owned;

/// 가운데에서 나누면 앞쪽은 앞 n개, 뒤쪽은 나머지가 원래 순서로 담긴다
#[test]
fn splits_in_the_middle_keeping_order() {
    let (first, second) = split_at_owned(vec![1, 2, 3, 4, 5], 2);
    assert_eq!(first, vec![1, 2]);
    assert_eq!(second, vec![3, 4, 5]);
}

/// n이 0이면 앞쪽은 비고 모든 원소가 뒤쪽에 담긴다
#[test]
fn zero_puts_everything_in_second() {
    let (first, second) = split_at_owned(vec![7, 8, 9], 0);
    assert!(first.is_empty());
    assert_eq!(second, vec![7, 8, 9]);
}

/// n이 길이와 같으면 모든 원소가 앞쪽에 담기고 뒤쪽은 빈다
#[test]
fn length_puts_everything_in_first() {
    let (first, second) = split_at_owned(vec![1, 2, 3], 3);
    assert_eq!(first, vec![1, 2, 3]);
    assert!(second.is_empty());
}

/// n이 길이보다 커도 패닉 없이 모든 원소가 앞쪽에 담긴다
#[test]
fn larger_than_length_does_not_panic() {
    let (first, second) = split_at_owned(vec![4, 5], 10);
    assert_eq!(first, vec![4, 5]);
    assert_eq!(second, Vec::<i32>::new());
}

/// 빈 벡터는 n과 관계없이 두 빈 벡터가 된다
#[test]
fn empty_input_gives_two_empty_vectors() {
    assert_eq!(split_at_owned(Vec::new(), 0), (Vec::new(), Vec::new()));
    assert_eq!(split_at_owned(Vec::new(), 3), (Vec::new(), Vec::new()));
}

/// 경계 바로 뒤의 원소는 뒤쪽의 첫 원소가 된다
#[test]
fn boundary_element_starts_second() {
    let (first, second) = split_at_owned(vec![10, 20, 30, 40], 1);
    assert_eq!(first, vec![10]);
    assert_eq!(second, vec![20, 30, 40]);
}
