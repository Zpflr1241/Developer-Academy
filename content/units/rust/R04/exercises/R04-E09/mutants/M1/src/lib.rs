/// v의 앞 n개와 나머지를 원래 순서대로 나누어 (앞쪽, 나머지)로 돌려준다.
pub fn split_at_owned(mut v: Vec<i32>, n: usize) -> (Vec<i32>, Vec<i32>) {
    let mut first = Vec::new();
    for _ in 0..n {
        first.push(v.remove(0));
    }
    (first, v)
}
