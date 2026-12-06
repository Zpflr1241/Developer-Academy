/// 바이트 길이가 limit 이하인 단어는 앞 벡터, 그보다 긴 단어는 뒤 벡터에 담아 (짧은 것들, 긴 것들)로 돌려준다.
/// 각 벡터 안의 순서는 입력 순서를 유지한다.
pub fn split_by_len(words: Vec<String>, limit: usize) -> (Vec<String>, Vec<String>) {
    let mut short = Vec::new();
    let mut long = Vec::new();
    for word in words {
        let mut copy = String::new();
        copy.push_str(word.as_str());
        if copy.len() <= limit {
            short.push(copy);
        } else {
            long.push(copy);
        }
    }
    (short, long)
}

/// 두 벡터의 원소를 a[0], b[0], a[1], b[1], ... 순으로 번갈아 합친다.
/// 한쪽이 먼저 끝나면 다른 쪽의 남은 원소를 순서대로 뒤에 이어 붙인다.
pub fn interleave(mut a: Vec<String>, mut b: Vec<String>) -> Vec<String> {
    let mut result = Vec::new();
    while !a.is_empty() || !b.is_empty() {
        if !a.is_empty() {
            result.push(a.remove(0));
        }
        if !b.is_empty() {
            result.push(b.remove(0));
        }
    }
    result
}

/// 벡터의 벡터를 앞에서부터 차례로 이어 붙여 하나의 벡터로 만든다.
pub fn flatten_groups(groups: Vec<Vec<String>>) -> Vec<String> {
    let mut result = Vec::new();
    for group in groups {
        for word in group {
            result.push(word);
        }
    }
    result
}
