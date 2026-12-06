/// `v`의 모든 원소의 합을 구해 `(v, 합)`으로 반환한다. 빈 벡터의 합은 0이다.
pub fn sum_with(v: Vec<i64>) -> (Vec<i64>, i64) {
    let mut total = 0;
    for i in 0..v.len() {
        if v[i] > 0 {
            total += v[i];
        }
    }
    (v, total)
}

/// 최댓값의 위치(0부터, 여러 개면 가장 앞)를 `(v, 위치)`로 반환한다. 빈 벡터이면 위치는 -1이다.
pub fn max_with_index(v: Vec<i64>) -> (Vec<i64>, i64) {
    if v.len() == 0 {
        return (v, -1);
    }
    let mut best = 0;
    for i in 1..v.len() {
        if v[i] > v[best] {
            best = i;
        }
    }
    (v, best as i64)
}

/// `v` 끝에 `value`를 `times`번 추가하고 `(v, 추가한 뒤의 길이)`를 반환한다.
pub fn repeat_append(mut v: Vec<i64>, value: i64, times: usize) -> (Vec<i64>, usize) {
    for _ in 0..times {
        v.push(value);
    }
    let len = v.len();
    (v, len)
}
