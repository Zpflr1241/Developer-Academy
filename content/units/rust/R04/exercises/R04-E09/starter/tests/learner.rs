use exercise::split_at_owned;

/// 가운데에서 나누면 앞쪽 벡터에 앞의 n개가 담긴다
#[test]
fn first_part_has_n_elements() {
    let (first, _second) = split_at_owned(vec![1, 2, 3, 4, 5], 2);
    assert_eq!(first, vec![1, 2]);
}

// 아래에 #[test] 함수를 더 작성한다. 함수 위에는 /// 한국어 설명 한 줄을 붙인다.
