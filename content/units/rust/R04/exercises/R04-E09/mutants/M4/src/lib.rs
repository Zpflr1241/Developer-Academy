/// v의 앞 n개와 나머지를 원래 순서대로 나누어 (앞쪽, 나머지)로 돌려준다.
pub fn split_at_owned(v: Vec<i32>, n: usize) -> (Vec<i32>, Vec<i32>) {
    let mut first = Vec::new();
    let mut second = Vec::new();
    let mut index = 0;
    for x in v {
        if index < n || index == 0 {
            first.push(x);
        } else {
            second.push(x);
        }
        index += 1;
    }
    (first, second)
}
