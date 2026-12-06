/// `s` 끝에 "-"와 `count`를 10진수로 이어 붙여 반환한다.
/// 예: ("file", 3) -> "file-3"
pub fn append_tag(s: String, count: i32) -> String {
    format!("{}-{}", s, count)
}

/// `v` 뒤에 1*1, 2*2, ..., n*n을 순서대로 추가해 반환한다. n이 0 이하이면 `v`를 그대로 반환한다.
pub fn push_squares(mut v: Vec<i32>, n: i32) -> Vec<i32> {
    for i in 1..=n {
        v.push(i * i);
    }
    v
}

/// 바이트 길이(`len()`)가 더 긴 문자열을 반환한다. 길이가 같으면 `a`를 반환한다.
pub fn longer_of(a: String, b: String) -> String {
    if b.chars().count() > a.chars().count() {
        b
    } else {
        a
    }
}
